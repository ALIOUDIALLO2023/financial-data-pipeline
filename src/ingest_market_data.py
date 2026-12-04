from pathlib import Path
from typing import Callable

import pandas as pd
import yfinance as yf

from src.load_assets import Asset


DownloadFunction = Callable[..., pd.DataFrame]


def _flatten_columns(frame: pd.DataFrame) -> pd.DataFrame:
    if isinstance(frame.columns, pd.MultiIndex):
        frame = frame.copy()
        if frame.columns.nlevels >= 2:
            frame.columns = [str(column[0]).strip().lower() for column in frame.columns]
        else:
            frame.columns = [str(column).strip().lower() for column in frame.columns]
    else:
        frame = frame.copy()
        frame.columns = [str(column).strip().lower() for column in frame.columns]
    return frame


def normalize_market_data(
    frame: pd.DataFrame,
    asset: Asset,
    source: str = "yfinance",
) -> pd.DataFrame:
    if frame is None or frame.empty:
        raise ValueError(f"No market data returned for {asset.symbol}")

    normalized = _flatten_columns(frame)
    normalized = normalized.reset_index()

    date_column = next((column for column in normalized.columns if column.lower() in {"date", "datetime", "index"}), None)
    if date_column is None:
        raise ValueError(f"Date column missing for {asset.symbol}")

    normalized = normalized.rename(columns={date_column: "date"})
    required = {"open", "high", "low", "close", "volume"}
    missing = required - set(normalized.columns)
    if missing:
        fields = ", ".join(sorted(missing))
        raise ValueError(f"Market data missing required columns for {asset.symbol}: {fields}")

    normalized["date"] = pd.to_datetime(normalized["date"], utc=True, errors="raise")
    normalized["symbol"] = asset.symbol
    normalized["name"] = asset.name
    normalized["currency"] = asset.currency
    normalized["source"] = source

    keep_columns = [
        "date", "symbol", "name", "currency", "source",
        "open", "high", "low", "close", "volume",
    ]
    available_columns = [column for column in keep_columns if column in normalized.columns]

    return normalized[available_columns].sort_values(["symbol", "date"]).reset_index(drop=True)


def fetch_market_history(
    asset: Asset,
    start_date: str,
    end_date: str | None = None,
    download: DownloadFunction = yf.download,
) -> pd.DataFrame:
    if not start_date:
        raise ValueError("start_date is required")

    try:
        frame = download(
            tickers=asset.symbol,
            start=start_date,
            end=end_date,
            auto_adjust=True,
            actions=True,
            progress=False,
            threads=False,
        )
    except Exception as exc:
        raise RuntimeError(f"Failed to download market data for {asset.symbol}: {exc}") from exc

    return normalize_market_data(frame, asset)


def fetch_assets(
    assets: list[Asset],
    start_date: str,
    end_date: str | None = None,
    raw_directory: str | Path | None = None,
) -> pd.DataFrame:
    frames = [fetch_market_history(asset, start_date, end_date) for asset in assets]

    combined = pd.concat(frames, ignore_index=True)
    if combined.duplicated(["date", "symbol"]).any():
        duplicate_count = int(combined.duplicated(["date", "symbol"]).sum())
        raise ValueError(f"Duplicate date-symbol rows detected: {duplicate_count}")

    if raw_directory is not None:
        destination = Path(raw_directory)
        destination.mkdir(parents=True, exist_ok=True)
        combined.to_parquet(destination / "daily_market_raw.parquet", index=False)

    return combined
