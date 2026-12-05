import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.merge_macro_market import export_macro_market


if __name__ == "__main__":
    market = pd.read_parquet(PROJECT_ROOT / "data" / "processed" / "daily_market_processed.parquet")
    fred = pd.read_parquet(PROJECT_ROOT / "data" / "raw" / "fred" / "dgs10.parquet")

    merged, output = export_macro_market(market, fred)
    print(f"macro_market_rows={len(merged)}")
    print(f"output={output}")
