import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.ingest_fred import run_fred_ingestion


if __name__ == "__main__":
    frame = run_fred_ingestion()
    print(f"fred_rows={len(frame)}")
