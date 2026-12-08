import json
import logging
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Callable, TypeVar

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.compute_indicators import compute_indicators
from src.config import ASSETS_FILE, PROCESSED_DATA_DIR, QUARANTINE_DATA_DIR, RAW_DATA_DIR
from src.export_market_data import export_market_data, summarize_market_quality
from src.ingest_fred import RAW_FRED_DIRECTORY, run_fred_ingestion, validate_date_range
from src.ingest_market_data import fetch_assets
from src.load_assets import load_assets
from src.merge_macro_market import export_macro_market


T = TypeVar("T")
REPORTS_DIR = PROJECT_ROOT / "reports"
LOGGER = logging.getLogger("financial_pipeline")
LOGGER.addHandler(logging.NullHandler())
LOGGER.propagate = False


class PipelineStepError(RuntimeError):
    """Raised when a pipeline step fails, with the failing step identified."""

    def __init__(self, message: str, step_name: str | None = None):
        super().__init__(message)
        self.step_name = step_name


@dataclass(frozen=True)
class PipelineResult:
    market_rows: int
    quarantined_rows: int
    fred_rows: int
    macro_market_rows: int
    indicator_rows: int
    output_paths: tuple[Path, ...]


def _run_step(step_name: str, operation: Callable[[], T]) -> T:
    LOGGER.info("Starting step: %s", step_name)
    try:
        result = operation()
    except Exception as exc:
        LOGGER.error("Step failed: %s; error type: %s", step_name, type(exc).__name__)
        raise PipelineStepError(
            f"Pipeline step '{step_name}' failed: {exc}", step_name=step_name
        ) from exc
    LOGGER.info("Completed step: %s", step_name)
    return result


def _resolve_date_range(
    start_date: str | None,
    end_date: str | None,
) -> tuple[str, str]:
    load_dotenv(PROJECT_ROOT / ".env")

    resolved_start = (start_date or os.getenv("DATA_START_DATE") or "2020-01-01").strip()
    configured_end = end_date if end_date is not None else os.getenv("DATA_END_DATE", "")
    resolved_end = configured_end.strip() or datetime.now(timezone.utc).date().isoformat()
    validate_date_range(resolved_start, resolved_end)
    return resolved_start, resolved_end


def _resolve_dbt_executable() -> str:
    executable_name = "dbt.exe" if os.name == "nt" else "dbt"
    executable = shutil.which("dbt")
    if executable:
        return executable

    candidate_directories = [
        Path(sys.prefix) / ("Scripts" if os.name == "nt" else "bin"),
        Path(sys.executable).parent / ("Scripts" if os.name == "nt" else "bin"),
        Path(sys.executable).parent,
    ]
    for directory in candidate_directories:
        candidate = directory / executable_name
        if candidate.is_file():
            return str(candidate)

    raise FileNotFoundError(
        "dbt executable was not found on PATH or in the active Python environment"
    )


def run_full_pipeline(
    start_date: str | None = None,
    end_date: str | None = None,
) -> PipelineResult:
    resolved_start, resolved_end = _run_step(
        "Resolve and validate date range",
        lambda: _resolve_date_range(start_date, end_date),
    )
    assets = _run_step("Load asset configuration", lambda: load_assets(ASSETS_FILE))
    raw_market = _run_step(
        "Ingest market data",
        lambda: fetch_assets(
            assets,
            start_date=resolved_start,
            end_date=resolved_end,
            raw_directory=RAW_DATA_DIR,
        ),
    )
    market, quarantined = _run_step(
        "Validate and export market data",
        lambda: export_market_data(RAW_DATA_DIR / "daily_market_raw.parquet"),
    )
    quality_report_path = REPORTS_DIR / "market_quality_latest.json"

    def write_quality_report() -> None:
        summary = summarize_market_quality(raw_market, market, quarantined)
        summary["generated_at_utc"] = datetime.now(timezone.utc).isoformat()
        summary["requested_start_date"] = resolved_start
        summary["requested_end_date"] = resolved_end
        quality_report_path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = quality_report_path.with_suffix(".json.tmp")
        temporary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
        temporary_path.replace(quality_report_path)

    _run_step("Write market quality report", write_quality_report)
    fred = _run_step(
        "Ingest FRED data",
        lambda: run_fred_ingestion(resolved_start, resolved_end),
    )
    macro_market, macro_market_path = _run_step(
        "Merge market and FRED data",
        lambda: export_macro_market(market, fred),
    )
    indicators = _run_step(
        "Calculate financial indicators",
        lambda: compute_indicators(macro_market),
    )

    indicators_path = PROCESSED_DATA_DIR / "market_indicators.parquet"
    indicators_path.parent.mkdir(parents=True, exist_ok=True)
    _run_step(
        "Export financial indicators",
        lambda: indicators.to_parquet(indicators_path, index=False),
    )
    dbt_executable = _run_step("Resolve dbt executable", _resolve_dbt_executable)
    _run_step(
        "Run dbt debug",
        lambda: subprocess.run(
            [dbt_executable, "debug", "--project-dir", "dbt_project", "--profiles-dir", "dbt_project"],
            cwd=PROJECT_ROOT,
            check=True,
            timeout=300,
        ),
    )
    _run_step(
        "Build dbt models and tests",
        lambda: subprocess.run(
            [dbt_executable, "build", "--project-dir", "dbt_project", "--profiles-dir", "dbt_project"],
            cwd=PROJECT_ROOT,
            check=True,
            timeout=900,
        ),
    )

    output_paths = [
        RAW_DATA_DIR / "daily_market_raw.parquet",
        PROCESSED_DATA_DIR / "daily_market_processed.parquet",
        RAW_FRED_DIRECTORY / "dgs10.parquet",
        macro_market_path,
        indicators_path,
        quality_report_path,
    ]
    if not quarantined.empty:
        output_paths.append(QUARANTINE_DATA_DIR / "daily_market_rejected.parquet")

    return PipelineResult(
        market_rows=len(market),
        quarantined_rows=len(quarantined),
        fred_rows=len(fred),
        macro_market_rows=len(macro_market),
        indicator_rows=len(indicators),
        output_paths=tuple(output_paths),
    )


def main() -> int:
    try:
        REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        handler = RotatingFileHandler(
            REPORTS_DIR / "pipeline.log", maxBytes=5_000_000, backupCount=5, encoding="utf-8"
        )
    except OSError:
        print("ERROR: Cannot initialize pipeline log", file=sys.stderr)
        return 1
    formatter = logging.Formatter("%(asctime)sZ %(levelname)s %(message)s")
    formatter.converter = time.gmtime
    handler.setFormatter(formatter)
    LOGGER.addHandler(handler)
    LOGGER.setLevel(logging.INFO)
    LOGGER.info("Pipeline started")
    try:
        result = run_full_pipeline()
        LOGGER.info("Pipeline completed")
    except Exception as exc:
        LOGGER.error("Pipeline failed; error type: %s", type(exc).__name__)
        if isinstance(exc, PipelineStepError) and exc.step_name:
            print(f"ERROR: Pipeline step '{exc.step_name}' failed", file=sys.stderr)
        else:
            print(f"ERROR: Pipeline failed ({type(exc).__name__})", file=sys.stderr)
        return 1
    finally:
        LOGGER.removeHandler(handler)
        handler.close()

    print(f"market_rows={result.market_rows}")
    print(f"quarantined_rows={result.quarantined_rows}")
    print(f"fred_rows={result.fred_rows}")
    print(f"macro_market_rows={result.macro_market_rows}")
    print(f"indicator_rows={result.indicator_rows}")
    for output_path in result.output_paths:
        print(f"output={output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())