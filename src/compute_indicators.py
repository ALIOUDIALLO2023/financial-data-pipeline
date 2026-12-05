import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {"date", "symbol", "close", "dgs10_value"}


def compute_indicators(macro_market: pd.DataFrame) -> pd.DataFrame:
    missing_columns = REQUIRED_COLUMNS - set(macro_market.columns)
    if missing_columns:
        raise ValueError(
            f"Missing required columns: {', '.join(sorted(missing_columns))}"
        )

    result = macro_market.copy()
    result["date"] = pd.to_datetime(result["date"], utc=True, errors="raise")
    if result["date"].isna().any():
        raise ValueError("Dates cannot be missing")
    if result["symbol"].isna().any() or result["symbol"].astype(str).str.strip().eq("").any():
        raise ValueError("Symbols cannot be missing or empty")
    if result.duplicated(["date", "symbol"]).any():
        raise ValueError("Date-symbol rows must be unique")

    result["close"] = pd.to_numeric(result["close"], errors="raise")
    close_values = result["close"].to_numpy(dtype=float)
    if not np.isfinite(close_values).all() or (close_values <= 0).any():
        raise ValueError("Close prices must be finite and greater than zero")

    result["dgs10_value"] = pd.to_numeric(result["dgs10_value"], errors="raise")
    dgs10_values = result["dgs10_value"].dropna().to_numpy(dtype=float)
    if not np.isfinite(dgs10_values).all():
        raise ValueError("Non-missing DGS10 values must be finite")

    result = result.sort_values(["symbol", "date"], kind="mergesort").reset_index(drop=True)
    grouped = result.groupby("symbol", sort=False)

    previous_close = grouped["close"].shift(1)
    result["simple_return"] = result["close"] / previous_close - 1
    result["log_return"] = np.log(result["close"] / previous_close)
    result["volatility_20d"] = grouped["log_return"].transform(
        lambda values: values.rolling(window=20, min_periods=20).std(ddof=1)
        * np.sqrt(252)
    )
    result["volatility_60d"] = grouped["log_return"].transform(
        lambda values: values.rolling(window=60, min_periods=60).std(ddof=1)
        * np.sqrt(252)
    )
    result["sma_20"] = grouped["close"].transform(
        lambda values: values.rolling(window=20, min_periods=20).mean()
    )
    result["sma_50"] = grouped["close"].transform(
        lambda values: values.rolling(window=50, min_periods=50).mean()
    )
    result["risk_free_daily"] = result["dgs10_value"] / (100 * 252)
    result["excess_return"] = result["simple_return"] - result["risk_free_daily"]

    return result