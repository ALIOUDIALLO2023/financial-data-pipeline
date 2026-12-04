from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
ASSETS_FILE = PROJECT_ROOT / "config" / "assets.yml"
RAW_DATA_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DATA_DIR = PROJECT_ROOT / "data" / "processed"
QUARANTINE_DATA_DIR = PROJECT_ROOT / "data" / "quarantine"
