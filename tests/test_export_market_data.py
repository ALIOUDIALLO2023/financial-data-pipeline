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


@pytest.mark.parametrize("column", ["open", "high", "low", "close", "volume"])
def test_validate_and_split_rejects_infinite_numbers(column):
    frame = valid_frame()
    frame[column] = frame[column].astype(float)
    frame.loc[0, column] = float("inf")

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


def test_quality_summary_flags_duplicates_gaps_and_large_moves():
    from src.export_market_data import summarize_market_quality

    frame = valid_frame()
    frame.loc[1, ["date", "open", "high", "low", "close"]] = [
        "2025-01-06", 130.0, 132.0, 129.0, 131.0
    ]
    frame = pd.concat([frame, frame.iloc[[1]]], ignore_index=True)
    valid, invalid = validate_and_split(frame)

    summary = summarize_market_quality(frame, valid, invalid)

    assert summary["raw_rows"] == 3
    assert summary["valid_rows"] == 2
    assert summary["rejected_rows"] == 1
    assert summary["duplicate_rows"] == 1
    assert summary["missing_weekdays_by_symbol"] == {"RY.TO": ["2025-01-03"]}
    assert summary["large_price_moves"][0]["symbol"] == "RY.TO"
    assert summary["large_price_moves"][0]["date"] == "2025-01-06"


def test_validate_accepts_tiny_rounding_difference():
    frame = valid_frame()
    frame.loc[0, "high"] = 101.0
    frame.loc[0, "close"] = 101.00000000000001
    valid, invalid = validate_and_split(frame)

    assert len(valid) == 2
    assert invalid.empty


def test_validate_accepts_tiny_low_rounding_difference():
    frame = valid_frame()
    frame.loc[0, "low"] = 100.00000000000001

    valid, invalid = validate_and_split(frame)

    assert len(valid) == 2
    assert invalid.empty

def test_validate_rejects_low_above_open():
    frame = valid_frame()
    frame.loc[0, "low"] = 100.1

    valid, invalid = validate_and_split(frame)

    assert len(valid) == 1
    assert len(invalid) == 1