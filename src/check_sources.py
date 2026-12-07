import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import ASSETS_FILE
from src.ingest_fred import fetch_fred_series
from src.ingest_market_data import fetch_market_history
from src.load_assets import load_assets
from src.run_operational_pipeline import send_failure_alert

REPORTS_DIR = PROJECT_ROOT / "reports"


def main() -> int:
    load_dotenv(PROJECT_ROOT / ".env")
    end = datetime.now(timezone.utc).date()
    start = end - timedelta(days=14)
    start_date, end_date = start.isoformat(), end.isoformat()
    failures = 0
    results = {}

    def market_check():
        assets = load_assets(ASSETS_FILE)
        if not assets:
            raise ValueError("No assets configured")
        return fetch_market_history(assets[0], start_date, end_date)

    checks = (
        ("yfinance", market_check),
        ("FRED", lambda: fetch_fred_series(start_date, end_date)),
    )
    for source, check in checks:
        try:
            frame = check()
            if frame.empty:
                raise ValueError("Source returned no observations")
            latest = frame["date"].max().date().isoformat()
            print(f"source={source} status=ok rows={len(frame)} latest_date={latest}")
            results[source] = {"status": "ok", "rows": len(frame), "latest_date": latest}
        except Exception as exc:
            failures += 1
            results[source] = {"status": "failed", "error_type": type(exc).__name__}
            print(f"source={source} status=failed error_type={type(exc).__name__}", file=sys.stderr)

    alert_status = "not_needed"
    if failures:
        try:
            alert_status = "launched" if send_failure_alert("source checks") else "unavailable"
        except Exception as exc:
            alert_status = "failed"
            print(f"ERROR: Source alert failed ({type(exc).__name__})", file=sys.stderr)

    report = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "start_date": start_date,
        "end_date": end_date,
        "sources": results,
        "alert_status": alert_status,
    }
    try:
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        report_path = REPORTS_DIR / "source_health_latest.json"
        temporary_path = report_path.with_suffix(".json.tmp")
        temporary_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
        temporary_path.replace(report_path)
    except OSError:
        print("ERROR: Cannot write source health report", file=sys.stderr)
        return 1
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())