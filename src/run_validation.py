import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import RAW_DATA_DIR
from src.export_market_data import export_market_data


if __name__ == "__main__":
    valid, invalid = export_market_data(RAW_DATA_DIR / "daily_market_raw.parquet")
    print(f"processed_rows={len(valid)}")
    print(f"quarantined_rows={len(invalid)}")
