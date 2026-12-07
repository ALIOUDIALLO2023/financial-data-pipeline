import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src import run_full_pipeline


SNAPSHOT_FILES = (
    Path("data/raw/daily_market_raw.parquet"),
    Path("data/raw/fred/dgs10.parquet"),
    Path("data/processed/daily_market_processed.parquet"),
    Path("data/processed/macro_market.parquet"),
    Path("data/processed/market_indicators.parquet"),
    Path("data/financial_data.duckdb"),
    Path("reports/market_quality_latest.json"),
    Path("reports/pipeline.log"),
)


def create_snapshot(project_root: Path, backup_root: Path) -> Path:
    quality_path = project_root / "reports" / "market_quality_latest.json"
    quality = json.loads(quality_path.read_text(encoding="utf-8"))
    files = list(SNAPSHOT_FILES)
    if quality["rejected_rows"]:
        files.append(Path("data/quarantine/daily_market_rejected.parquet"))

    backup_root.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now(timezone.utc)
    snapshot_name = f"{timestamp:%Y%m%dT%H%M%SZ}-{uuid4().hex[:8]}"
    destination = backup_root / snapshot_name
    with tempfile.TemporaryDirectory(prefix=".snapshot-", dir=backup_root) as temporary:
        temporary_path = Path(temporary)
        manifest = {"created_at_utc": timestamp.isoformat(), "files": {}}
        for relative_path in files:
            source = project_root / relative_path
            if not source.is_file():
                raise FileNotFoundError(f"Snapshot source not found: {relative_path}")
            target = temporary_path / relative_path
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)
            digest = hashlib.sha256()
            with target.open("rb") as copied_file:
                for block in iter(lambda: copied_file.read(1024 * 1024), b""):
                    digest.update(block)
            manifest["files"][relative_path.as_posix()] = digest.hexdigest()
        (temporary_path / "manifest.json").write_text(
            json.dumps(manifest, indent=2), encoding="utf-8"
        )
        temporary_path.replace(destination)
    return destination


def send_failure_alert(stage: str) -> bool:
    if sys.platform != "win32":
        return False
    messages = {
        "pipeline": "Echec du pipeline. Consultez reports/pipeline.log.",
        "backup": "Echec de la sauvegarde. Consultez reports/pipeline.log.",
        "source checks": "Echec du controle des sources. Consultez reports/source_health_latest.json.",
        "test": "Test de notification du pipeline financier.",
    }
    if stage not in messages:
        raise ValueError("Unknown notification stage")
    powershell = shutil.which("powershell.exe")
    if not powershell:
        raise FileNotFoundError("Windows PowerShell was not found")
    command = (
        "$shell = New-Object -ComObject WScript.Shell; "
        f"[void]$shell.Popup('{messages[stage]}', 15, 'Pipeline financier', 48)"
    )
    subprocess.Popen(
        [powershell, "-NoProfile", "-NonInteractive", "-WindowStyle", "Hidden", "-Command", command],
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    return True


def record_operational_event(message: str) -> None:
    log_path = PROJECT_ROOT / "reports" / "pipeline.log"
    try:
        log_path.parent.mkdir(parents=True, exist_ok=True)
        with log_path.open("a", encoding="utf-8") as log:
            log.write(f"{datetime.now(timezone.utc).isoformat()} {message}\n")
    except OSError:
        print("ERROR: Cannot write operational log", file=sys.stderr)


def main() -> int:
    load_dotenv(PROJECT_ROOT / ".env")
    stage = "pipeline"
    result = run_full_pipeline.main()
    if result == 0:
        try:
            stage = "backup"
            backup_root = Path(os.getenv("PIPELINE_BACKUP_DIR") or PROJECT_ROOT / "backups")
            snapshot = create_snapshot(PROJECT_ROOT, backup_root.expanduser())
            record_operational_event("Backup completed")
            print(f"backup={snapshot}")
            return 0
        except Exception as exc:
            record_operational_event(f"Backup failed; error type: {type(exc).__name__}")
            print("ERROR: Backup failed", file=sys.stderr)

    try:
        if send_failure_alert(stage):
            record_operational_event("Failure notification launched")
        else:
            record_operational_event("Failure notification unavailable")
    except Exception as exc:
        record_operational_event(f"Failure alert failed; error type: {type(exc).__name__}")
        print("ERROR: Failure alert could not be sent", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())