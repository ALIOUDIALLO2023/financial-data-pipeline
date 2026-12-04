from pathlib import Path

import pandas as pd
import pytest

from src.export_market_data import export_market_data, validate_and_split


def valid_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": ["2025-01-02", "2025-01-03"],
            "symbol": ["RY.TO", "RY.TO"],
            "name": ["Royal Bank", "Royal Bank"],
            "currency": ["CAD", "CAD"],
            "source": ["yfinance", "yfinance"],
            "open": [100.0, 101.0],
            "high": [102.0, 103.0],
            "low": [99.0, 100.0],
            "close": [101.0, 102.0],
            "volume": [1000, 1200],
        }
    )


def test_validate_and_split_accepts_valid_rows():
    valid, invalid = validate_and_split(valid_frame())

    assert len(valid) == 2
    assert invalid.empty


def test_validate_and_split_rejects_ohlc_and_duplicate():
    frame = valid_frame()
    frame.loc[0, "high"] = 98.0
    frame = pd.concat([frame, frame.iloc[[1]]], ignore_index=True)

    valid, invalid = validate_and_split(frame)

    assert len(valid) == 1
    assert len(invalid) == 2


def test_validate_and_split_rejects_missing_symbol():
    frame = valid_frame()
    frame.loc[0, "symbol"] = ""

    valid, invalid = validate_and_split(frame)

    assert len(valid) == 1
    assert len(invalid) == 1


def test_export_market_data_round_trip(tmp_path: Path):
    source = tmp_path / "raw.parquet"
    processed = tmp_path / "processed"
    quarantine = tmp_path / "quarantine"
    valid_frame().to_parquet(source, index=False)

    valid, invalid = export_market_data(source, processed, quarantine)

    exported = pd.read_parquet(processed / "daily_market_processed.parquet")
    assert len(valid) == 2
    assert invalid.empty
    assert len(exported) == 2
    assert not exported.index.names or all(name is None for name in exported.index.names)


def test_export_market_data_requires_source(tmp_path: Path):
    with pytest.raises(FileNotFoundError):
        export_market_data(tmp_path / "missing.parquet")
