import pandas as pd

from src.merge_macro_market import export_macro_market, merge_macro_market


def market_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": ["2025-01-03", "2025-01-06", "2025-01-07"],
            "symbol": ["RY.TO", "RY.TO", "RY.TO"],
            "name": ["Royal Bank", "Royal Bank", "Royal Bank"],
            "currency": ["CAD", "CAD", "CAD"],
            "source": ["yfinance", "yfinance", "yfinance"],
            "open": [100.0, 101.0, 102.0],
            "high": [102.0, 103.0, 104.0],
            "low": [99.0, 100.0, 101.0],
            "close": [101.0, 102.0, 103.0],
            "volume": [1000, 1200, 1300],
        }
    )


def fred_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": ["2025-01-02", "2025-01-07"],
            "series_id": ["DGS10", "DGS10"],
            "value": [4.57, 4.67],
            "source": ["FRED", "FRED"],
        }
    )


def test_merge_uses_latest_known_value():
    result = merge_macro_market(market_frame(), fred_frame())

    assert len(result) == 3
    assert result.loc[0, "dgs10_value"] == 4.57
    assert result.loc[1, "dgs10_value"] == 4.57
    assert result.loc[2, "dgs10_value"] == 4.67


def test_merge_does_not_use_future_value():
    market = market_frame().iloc[[0]].copy()
    fred = fred_frame().iloc[[1]].copy()

    result = merge_macro_market(market, fred)

    assert pd.isna(result.loc[0, "dgs10_value"])


def test_merge_preserves_multiple_assets():
    market = market_frame()
    market = pd.concat([market, market.assign(symbol="SPY")], ignore_index=True)

    result = merge_macro_market(market, fred_frame())

    assert len(result) == 6
    assert set(result["symbol"]) == {"RY.TO", "SPY"}


def test_merge_normalizes_mixed_datetime_units():
    market = market_frame()
    market["date"] = pd.to_datetime(market["date"], utc=True).astype("datetime64[ms, UTC]")
    fred = fred_frame()
    fred["date"] = pd.to_datetime(fred["date"], utc=True).astype("datetime64[us, UTC]")

    result = merge_macro_market(market, fred)

    assert len(result) == 3


def test_merge_rejects_duplicate_fred_dates():
    fred = pd.concat([fred_frame(), fred_frame().iloc[[0]]], ignore_index=True)

    try:
        merge_macro_market(market_frame(), fred)
    except ValueError as exc:
        assert "FRED dates must be unique" in str(exc)
    else:
        raise AssertionError("Duplicate FRED dates should be rejected")


def test_export_macro_market_round_trip(tmp_path):
    merged, output = export_macro_market(market_frame(), fred_frame(), tmp_path)

    exported = pd.read_parquet(output)
    assert len(merged) == 3
    assert len(exported) == 3
    assert output.name == "macro_market.parquet"
