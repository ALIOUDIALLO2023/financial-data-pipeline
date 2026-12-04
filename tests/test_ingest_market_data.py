import pandas as pd
import pytest

from src.ingest_market_data import fetch_market_history, normalize_market_data
from src.load_assets import Asset


ASSET = Asset(symbol="RY.TO", name="Royal Bank of Canada", currency="CAD")


def market_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Open": [100.0, 101.0],
            "High": [102.0, 103.0],
            "Low": [99.0, 100.0],
            "Close": [101.0, 102.0],
            "Volume": [1000, 1200],
        },
        index=pd.to_datetime(["2026-01-02", "2026-01-05"]),
    )


def test_normalize_market_data_adds_metadata():
    result = normalize_market_data(market_frame(), ASSET)

    assert len(result) == 2
    assert list(result.columns) == [
        "date", "symbol", "name", "currency", "source",
        "open", "high", "low", "close", "volume",
    ]
    assert result["symbol"].eq("RY.TO").all()
    assert result["currency"].eq("CAD").all()


def test_normalize_market_data_handles_yfinance_multiindex_columns():
    index = pd.to_datetime(["2025-01-02"])
    columns = pd.MultiIndex.from_tuples([
        ("Open", "XIU.TO"),
        ("High", "XIU.TO"),
        ("Low", "XIU.TO"),
        ("Close", "XIU.TO"),
        ("Volume", "XIU.TO"),
    ])
    frame = pd.DataFrame([[35.0, 36.0, 34.0, 35.5, 1000]], index=index, columns=columns)

    result = normalize_market_data(frame, Asset("XIU.TO", "iShares", "CAD"))

    assert result.loc[0, "close"] == 35.5
    assert result.loc[0, "symbol"] == "XIU.TO"


def test_normalize_market_data_rejects_empty_frame():
    with pytest.raises(ValueError, match="No market data returned"):
        normalize_market_data(pd.DataFrame(), ASSET)


def test_normalize_market_data_rejects_missing_column():
    frame = market_frame().drop(columns="Volume")

    with pytest.raises(ValueError, match="volume"):
        normalize_market_data(frame, ASSET)


def test_fetch_market_history_uses_download_function():
    result = fetch_market_history(
        ASSET,
        start_date="2026-01-01",
        end_date="2026-01-10",
        download=lambda **kwargs: market_frame(),
    )

    assert len(result) == 2
    assert result.iloc[0]["symbol"] == "RY.TO"


def test_fetch_market_history_wraps_download_error():
    def failing_download(**kwargs):
        raise ConnectionError("network unavailable")

    with pytest.raises(RuntimeError, match="Failed to download"):
        fetch_market_history(
            ASSET,
            start_date="2026-01-01",
            download=failing_download,
        )


def test_fetch_market_history_requires_start_date():
    with pytest.raises(ValueError, match="start_date is required"):
        fetch_market_history(ASSET, start_date="")
