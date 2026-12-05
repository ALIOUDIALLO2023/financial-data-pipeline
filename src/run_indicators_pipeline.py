import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.compute_indicators import compute_indicators
from src.config import PROCESSED_DATA_DIR


def run_indicators_pipeline() -> tuple[pd.DataFrame, Path]:
    source_path = PROCESSED_DATA_DIR / "macro_market.parquet"
    if not source_path.exists():
        raise FileNotFoundError(f"Input file not found: {source_path}")

    macro_market = pd.read_parquet(source_path)
    indicators = compute_indicators(macro_market)

    output_path = PROCESSED_DATA_DIR / "market_indicators.parquet"
    indicators.to_parquet(output_path, index=False)
    return indicators, output_path


if __name__ == "__main__":
    result, output = run_indicators_pipeline()
    print(f"market_indicators_rows={len(result)}")
    print(f"output={output}")