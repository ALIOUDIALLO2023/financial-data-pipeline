from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "market_indicators.parquet"


def create_dbt_ci_fixture() -> Path:
    rows = []
    for symbol, name, currency, base_close in [
        ("RY.TO", "Royal Bank", "CAD", 100.0),
        ("SPY", "SPDR S&P 500", "USD", 500.0),
        ("XIU.TO", "iShares S&P/TSX 60", "CAD", 30.0),
    ]:
        for day_offset in range(2):
            close = base_close + day_offset
            rows.append(
                {
                    "date": pd.Timestamp("2025-01-02", tz="UTC")
                    + pd.Timedelta(days=day_offset),
                    "symbol": symbol,
                    "name": name,
                    "currency": currency,
                    "source": "ci_fixture",
                    "open": close - 0.5,
                    "high": close + 1.0,
                    "low": close - 1.0,
                    "close": close,
                    "volume": 1000 + day_offset,
                    "series_id": "DGS10",
                    "dgs10_value": 4.2,
                    "fred_source": "FRED",
                    "simple_return": 0.01 if day_offset else None,
                    "log_return": 0.00995 if day_offset else None,
                    "volatility_20d": None,
                    "volatility_60d": None,
                    "sma_20": None,
                    "sma_50": None,
                    "risk_free_daily": 4.2 / (100 * 252),
                    "excess_return": 0.01 - 4.2 / (100 * 252)
                    if day_offset
                    else None,
                }
            )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_parquet(OUTPUT_PATH, index=False)
    return OUTPUT_PATH


if __name__ == "__main__":
    print(create_dbt_ci_fixture())