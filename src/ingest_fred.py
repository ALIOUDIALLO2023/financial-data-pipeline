from pathlib import Path
from typing import Callable

import pandas as pd
from dotenv import load_dotenv
from fredapi import Fred

from src.config import PROJECT_ROOT


SERIES_ID = "DGS10"
RAW_FRED_DIRECTORY = PROJECT_ROOT / "data" / "raw" / "fred"


SeriesLoader = Callable[[str, str, str], pd.Series]


def get_fred_api_key() -> str:
    load_dotenv(PROJECT_ROOT / ".env")

    import os

    api_key = os.getenv("FRED_API_KEY", "").strip()
    if not api_key or api_key == "your_fred_api_key_here":
        raise RuntimeError("FRED_API_KEY is missing. Enter it in the local .env file.")
    return api_key


def validate_date_range(start_date: str, end_date: str) -> tuple[pd.Timestamp, pd.Timestamp]:
    try:
        start = pd.to_datetime(start_date, utc=True, errors="raise")
        end = pd.to_datetime(end_date, utc=True, errors="raise")
    except (TypeError, ValueError) as exc:
        raise ValueError("FRED start and end dates must use YYYY-MM-DD format") from exc

    if start > end:
        raise ValueError("FRED start date cannot be after end date")
    return start, end


def normalize_fred_series(series: pd.Series, series_id: str = SERIES_ID) -> pd.DataFrame:
    if not isinstance(series, pd.Series) or series.empty:
        raise ValueError(f"No FRED data returned for {series_id}")

    frame = series.rename("value").to_frame().reset_index()
    date_column = frame.columns[0]
    frame = frame.rename(columns={date_column: "date"})

    frame["date"] = pd.to_datetime(frame["date"], utc=True, errors="raise")
    if frame["date"].duplicated().any():
        raise ValueError(f"Duplicate FRED dates detected for {series_id}")

    frame["value"] = pd.to_numeric(frame["value"], errors="coerce")
    if frame["value"].isna().any():
        raise ValueError(f"Missing or non-numeric FRED values detected for {series_id}")

    frame["series_id"] = series_id
    frame["source"] = "FRED"

    return frame[["date", "series_id", "value", "source"]].sort_values("date").reset_index(drop=True)


def fetch_fred_series(
    start_date: str,
    end_date: str,
    series_id: str = SERIES_ID,
    loader: SeriesLoader | None = None,
    api_key: str | None = None,
) -> pd.DataFrame:
    validate_date_range(start_date, end_date)

    if loader is None:
        key = api_key or get_fred_api_key()
        fred = Fred(api_key=key)
        loader = fred.get_series

    try:
        series = loader(series_id, start_date, end_date)
    except Exception as exc:
        raise RuntimeError(f"Failed to download FRED series {series_id}: {exc}") from exc

    series = pd.to_numeric(series.replace(".", pd.NA), errors="coerce").dropna()
    if series.empty:
        raise ValueError(f"No numeric FRED observations returned for {series_id}")

    return normalize_fred_series(series, series_id)


def export_fred_series(
    frame: pd.DataFrame,
    output_directory: str | Path = RAW_FRED_DIRECTORY,
) -> Path:
    destination = Path(output_directory)
    destination.mkdir(parents=True, exist_ok=True)

    output_path = destination / "dgs10.parquet"
    frame.to_parquet(output_path, index=False)
    return output_path


def run_fred_ingestion(
    start_date: str = "2025-01-01",
    end_date: str = "2025-03-31",
) -> pd.DataFrame:
    frame = fetch_fred_series(start_date, end_date)
    export_fred_series(frame)
    return frame
