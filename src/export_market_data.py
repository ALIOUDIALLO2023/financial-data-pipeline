from pathlib import Path

import numpy as np
import pandas as pd

from src.config import (
    PROCESSED_DATA_DIR,
    QUARANTINE_DATA_DIR,
    RAW_DATA_DIR,
)


REQUIRED_COLUMNS = [
    "date",
    "symbol",
    "name",
    "currency",
    "source",
    "open",
    "high",
    "low",
    "close",
    "volume",
]


def validate_and_split(frame: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    missing = set(REQUIRED_COLUMNS) - set(frame.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")

    clean = frame[REQUIRED_COLUMNS].copy()
    clean["date"] = pd.to_datetime(clean["date"], utc=True, errors="coerce")

    invalid = pd.Series(False, index=clean.index)
    invalid |= clean["date"].isna()

    text_columns = ["symbol", "name", "currency", "source"]
    for column in text_columns:
        invalid |= clean[column].isna() | clean[column].astype(str).str.strip().eq("")

    numeric_columns = ["open", "high", "low", "close"]
    for column in numeric_columns:
        clean[column] = pd.to_numeric(clean[column], errors="coerce")
        invalid |= clean[column].isna() | ~np.isfinite(clean[column]) | clean[column].le(0)

    clean["volume"] = pd.to_numeric(clean["volume"], errors="coerce")
    invalid |= clean["volume"].isna() | ~np.isfinite(clean["volume"]) | clean["volume"].lt(0)

    def superieur_ou_proche(premier, second):
        return premier.ge(second) | np.isclose(
            premier, second, rtol=1e-12, atol=0.0
        )

    valid_ohlc = (
        superieur_ou_proche(clean["high"], clean["low"])
        & superieur_ou_proche(clean["high"], clean["open"])
        & superieur_ou_proche(clean["high"], clean["close"])
        & superieur_ou_proche(clean["open"], clean["low"])
        & superieur_ou_proche(clean["close"], clean["low"])
    )
    invalid |= ~valid_ohlc

    duplicates = clean.duplicated(["date", "symbol"], keep="first")
    invalid |= duplicates

    valid = clean.loc[~invalid].copy()
    invalid_rows = clean.loc[invalid].copy()

    valid = valid.sort_values(["symbol", "date"]).reset_index(drop=True)
    invalid_rows = invalid_rows.sort_values(["symbol", "date"], na_position="last").reset_index(drop=True)

    return valid, invalid_rows


def summarize_market_quality(
    raw: pd.DataFrame,
    valid: pd.DataFrame,
    rejected: pd.DataFrame,
    large_move_threshold: float = 0.20,
) -> dict:
    if large_move_threshold <= 0:
        raise ValueError("large_move_threshold must be positive")

    keys = raw[["date", "symbol"]].copy()
    keys["date"] = pd.to_datetime(keys["date"], utc=True, errors="coerce")
    keys = keys.dropna(subset=["date", "symbol"])
    keys = keys.loc[keys["symbol"].astype(str).str.strip().ne("")]

    missing_weekdays = {}
    large_moves = []
    for symbol, group in valid.sort_values(["symbol", "date"]).groupby("symbol"):
        dates = pd.DatetimeIndex(group["date"]).normalize().unique()
        expected = pd.bdate_range(dates.min(), dates.max())
        missing = expected.difference(dates)
        if not missing.empty:
            missing_weekdays[str(symbol)] = [date.date().isoformat() for date in missing]

        returns = group["close"].pct_change(fill_method=None)
        for index in returns.index[returns.abs().ge(large_move_threshold)]:
            large_moves.append(
                {
                    "symbol": str(symbol),
                    "date": group.loc[index, "date"].date().isoformat(),
                    "return": float(returns.loc[index]),
                }
            )

    return {
        "raw_rows": len(raw),
        "valid_rows": len(valid),
        "rejected_rows": len(rejected),
        "duplicate_rows": int(keys.duplicated(["date", "symbol"]).sum()),
        "missing_weekdays_by_symbol": missing_weekdays,
        "large_move_threshold": large_move_threshold,
        "large_price_moves": large_moves,
    }


def export_market_data(
    input_path: str | Path,
    processed_directory: str | Path = PROCESSED_DATA_DIR,
    quarantine_directory: str | Path = QUARANTINE_DATA_DIR,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    source = Path(input_path)
    if not source.is_file():
        raise FileNotFoundError(f"Raw market data not found: {source}")

    raw = pd.read_parquet(source)
    valid, invalid = validate_and_split(raw)

    processed = Path(processed_directory)
    quarantine = Path(quarantine_directory)
    processed.mkdir(parents=True, exist_ok=True)
    quarantine.mkdir(parents=True, exist_ok=True)

    valid.to_parquet(processed / "daily_market_processed.parquet", index=False)
    if not invalid.empty:
        invalid.to_parquet(quarantine / "daily_market_rejected.parquet", index=False)

    return valid, invalid
