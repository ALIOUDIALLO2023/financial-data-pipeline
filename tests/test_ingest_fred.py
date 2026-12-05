from pathlib import Path

import pandas as pd
import pytest

from src.ingest_fred import (
    export_fred_series,
    fetch_fred_series,
    get_fred_api_key,
    normalize_fred_series,
    validate_date_range,
)


def fred_series() -> pd.Series:
    return pd.Series(
        [4.40, 4.50, 4.45],
        index=pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06"]),
        name="DGS10",
    )


def test_normalize_fred_series():
    result = normalize_fred_series(fred_series())

    assert len(result) == 3
    assert list(result.columns) == ["date", "series_id", "value", "source"]
    assert result["series_id"].eq("DGS10").all()
    assert str(result["date"].dt.tz) == "UTC"


def test_normalize_rejects_duplicate_dates():
    frame = fred_series()
    frame.index = pd.to_datetime(["2025-01-02", "2025-01-02", "2025-01-06"])

    with pytest.raises(ValueError, match="Duplicate FRED dates"):
        normalize_fred_series(frame)


def test_normalize_rejects_missing_values():
    frame = fred_series()
    frame.iloc[1] = None

    with pytest.raises(ValueError, match="Missing or non-numeric"):
        normalize_fred_series(frame)


def test_validate_date_range():
    start, end = validate_date_range("2025-01-01", "2025-03-31")

    assert str(start.date()) == "2025-01-01"
    assert str(end.date()) == "2025-03-31"


def test_validate_date_range_rejects_reverse_dates():
    with pytest.raises(ValueError, match="cannot be after"):
        validate_date_range("2025-03-31", "2025-01-01")


def test_fetch_uses_injected_loader():
    def loader(series_id: str, start: str, end: str) -> pd.Series:
        assert series_id == "DGS10"
        return fred_series()

    result = fetch_fred_series(
        "2025-01-01",
        "2025-03-31",
        loader=loader,
        api_key="test-key",
    )

    assert len(result) == 3


def test_fetch_removes_missing_fred_observations():
    def loader(series_id: str, start: str, end: str) -> pd.Series:
        return pd.Series(
            [4.40, None, 4.45],
            index=pd.to_datetime(["2025-01-02", "2025-01-03", "2025-01-06"]),
        )

    result = fetch_fred_series(
        "2025-01-01",
        "2025-03-31",
        loader=loader,
        api_key="test-key",
    )

    assert len(result) == 2


def test_export_fred_round_trip(tmp_path: Path):
    frame = normalize_fred_series(fred_series())

    output = export_fred_series(frame, tmp_path)

    exported = pd.read_parquet(output)
    assert len(exported) == 3
    assert output.name == "dgs10.parquet"


def test_missing_api_key(monkeypatch):
    monkeypatch.delenv("FRED_API_KEY", raising=False)
    monkeypatch.setattr("src.ingest_fred.load_dotenv", lambda *args, **kwargs: None)

    with pytest.raises(RuntimeError, match="FRED_API_KEY"):
        get_fred_api_key()
