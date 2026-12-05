from pathlib import Path

import pandas as pd

from src.config import PROCESSED_DATA_DIR


MARKET_REQUIRED_COLUMNS = [
    "date", "symbol", "name", "currency", "source",
    "open", "high", "low", "close", "volume",
]
FRED_REQUIRED_COLUMNS = ["date", "series_id", "value", "source"]


def merge_macro_market(
    market: pd.DataFrame,
    fred: pd.DataFrame,
) -> pd.DataFrame:
    missing_market = set(MARKET_REQUIRED_COLUMNS) - set(market.columns)
    if missing_market:
        raise ValueError(
            f"Missing market columns: {', '.join(sorted(missing_market))}"
        )

    missing_fred = set(FRED_REQUIRED_COLUMNS) - set(fred.columns)
    if missing_fred:
        raise ValueError(f"Missing FRED columns: {', '.join(sorted(missing_fred))}")

    market_clean = market[MARKET_REQUIRED_COLUMNS].copy()
    fred_clean = fred[FRED_REQUIRED_COLUMNS].copy()

    market_clean["date"] = pd.to_datetime(market_clean["date"], utc=True, errors="raise").astype("datetime64[ns, UTC]")
    fred_clean["date"] = pd.to_datetime(fred_clean["date"], utc=True, errors="raise").astype("datetime64[ns, UTC]")
    fred_clean["value"] = pd.to_numeric(fred_clean["value"], errors="raise")

    if market_clean["date"].isna().any():
        raise ValueError("Market dates cannot be missing")
    if fred_clean["date"].isna().any():
        raise ValueError("FRED dates cannot be missing")
    if fred_clean.duplicated("date").any():
        raise ValueError("FRED dates must be unique")

    market_clean = market_clean.sort_values(["symbol", "date"])
    fred_clean = fred_clean.sort_values("date")

    merged_parts: list[pd.DataFrame] = []
    for symbol, symbol_market in market_clean.groupby("symbol", sort=False):
        symbol_market = symbol_market.sort_values("date")
        symbol_merged = pd.merge_asof(
            symbol_market,
            fred_clean.rename(columns={"value": "dgs10_value", "source": "fred_source"}),
            on="date",
            direction="backward",
            allow_exact_matches=True,
        )
        symbol_merged["series_id"] = symbol_merged["series_id"].where(
            symbol_merged["dgs10_value"].notna(),
            None,
        )
        merged_parts.append(symbol_merged)

    merged = pd.concat(merged_parts, ignore_index=True)
    merged = merged.sort_values(["symbol", "date"]).reset_index(drop=True)

    if len(merged) != len(market_clean):
        raise ValueError("Merge changed the number of market rows")
    if merged.duplicated(["date", "symbol"]).any():
        raise ValueError("Merge created duplicate date-symbol rows")

    return merged


def export_macro_market(
    market: pd.DataFrame,
    fred: pd.DataFrame,
    output_directory: str | Path = PROCESSED_DATA_DIR,
) -> tuple[pd.DataFrame, Path]:
    merged = merge_macro_market(market, fred)

    destination = Path(output_directory)
    destination.mkdir(parents=True, exist_ok=True)
    output_path = destination / "macro_market.parquet"
    merged.to_parquet(output_path, index=False)

    return merged, output_path
