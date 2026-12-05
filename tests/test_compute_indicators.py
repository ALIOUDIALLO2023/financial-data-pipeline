import numpy as np
import pandas as pd
import pytest

from src.compute_indicators import compute_indicators


def macro_market_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": pd.date_range("2025-01-01", periods=65, tz="UTC"),
            "symbol": ["AAA"] * 65,
            "close": np.arange(100.0, 165.0),
            "dgs10_value": [4.2] * 65,
            "source": ["yfinance"] * 65,
        }
    )


def test_returns_match_simple_and_log_formulas():
    frame = pd.DataFrame(
        {
            "date": pd.date_range("2025-01-01", periods=3, tz="UTC"),
            "symbol": ["AAA"] * 3,
            "close": [100.0, 110.0, 99.0],
            "dgs10_value": [4.0] * 3,
        }
    )

    result = compute_indicators(frame)

    assert pd.isna(result.loc[0, "simple_return"])
    assert pd.isna(result.loc[0, "log_return"])
    assert result.loc[1, "simple_return"] == pytest.approx(0.1)
    assert result.loc[1, "log_return"] == pytest.approx(np.log(1.1))
    assert result.loc[2, "simple_return"] == pytest.approx(-0.1)
    assert result.loc[2, "log_return"] == pytest.approx(np.log(0.9))


def test_indicators_are_isolated_by_symbol_and_sorted_chronologically():
    frame = pd.DataFrame(
        {
            "date": ["2025-01-02", "2025-01-01", "2025-01-02", "2025-01-01"],
            "symbol": ["AAA", "AAA", "BBB", "BBB"],
            "close": [110.0, 100.0, 220.0, 200.0],
            "dgs10_value": [4.0] * 4,
        }
    )

    result = compute_indicators(frame)

    assert result[["symbol", "date"]].to_records(index=False).tolist() == [
        ("AAA", pd.Timestamp("2025-01-01", tz="UTC")),
        ("AAA", pd.Timestamp("2025-01-02", tz="UTC")),
        ("BBB", pd.Timestamp("2025-01-01", tz="UTC")),
        ("BBB", pd.Timestamp("2025-01-02", tz="UTC")),
    ]
    assert pd.isna(result.loc[0, "simple_return"])
    assert pd.isna(result.loc[2, "simple_return"])
    assert result.loc[1, "simple_return"] == pytest.approx(0.1)
    assert result.loc[3, "simple_return"] == pytest.approx(0.1)


def test_rolling_volatility_uses_full_window_sample_std_and_annualization():
    frame = macro_market_frame()
    frame["close"] = 100 * np.exp(np.arange(65) * 0.01)

    result = compute_indicators(frame)
    returns = result["log_return"]

    assert result["volatility_20d"].iloc[:20].isna().all()
    assert result.loc[20, "volatility_20d"] == pytest.approx(
        returns.iloc[1:21].std(ddof=1) * np.sqrt(252)
    )
    assert result["volatility_60d"].iloc[:60].isna().all()
    assert result.loc[60, "volatility_60d"] == pytest.approx(
        returns.iloc[1:61].std(ddof=1) * np.sqrt(252)
    )


def test_moving_averages_require_complete_windows():
    result = compute_indicators(macro_market_frame())

    assert result["sma_20"].iloc[:19].isna().all()
    assert result.loc[19, "sma_20"] == pytest.approx(np.mean(np.arange(100.0, 120.0)))
    assert result["sma_50"].iloc[:49].isna().all()
    assert result.loc[49, "sma_50"] == pytest.approx(np.mean(np.arange(100.0, 150.0)))


def test_risk_free_rate_and_excess_return_are_calculated_in_decimal_units():
    result = compute_indicators(macro_market_frame().iloc[:2])

    assert result.loc[0, "risk_free_daily"] == pytest.approx(4.2 / (100 * 252))
    assert result.loc[1, "excess_return"] == pytest.approx(
        result.loc[1, "simple_return"] - 4.2 / (100 * 252)
    )


def test_missing_dgs10_propagates_to_risk_free_and_excess_return():
    frame = macro_market_frame().iloc[:3].copy()
    frame.loc[1, "dgs10_value"] = np.nan

    result = compute_indicators(frame)

    assert pd.isna(result.loc[1, "risk_free_daily"])
    assert pd.isna(result.loc[1, "excess_return"])


def test_future_observation_does_not_change_prior_indicators():
    frame = macro_market_frame()
    original = compute_indicators(frame.iloc[:30])
    extended = compute_indicators(
        pd.concat(
            [
                frame.iloc[:30],
                pd.DataFrame(
                    {
                        "date": [pd.Timestamp("2025-04-01", tz="UTC")],
                        "symbol": ["AAA"],
                        "close": [10000.0],
                        "dgs10_value": [7.0],
                    }
                ),
            ],
            ignore_index=True,
        )
    )

    pd.testing.assert_frame_equal(
        original.iloc[:, -8:].reset_index(drop=True),
        extended.iloc[:30, -8:].reset_index(drop=True),
    )


def test_rejects_duplicate_date_symbol_rows():
    frame = macro_market_frame().iloc[:2]
    frame.loc[1, "date"] = frame.loc[0, "date"]

    with pytest.raises(ValueError, match="Date-symbol rows must be unique"):
        compute_indicators(frame)


@pytest.mark.parametrize("invalid_close", [0, -1, np.inf, np.nan])
def test_rejects_non_positive_or_non_finite_close(invalid_close):
    frame = macro_market_frame().iloc[:2].copy()
    frame.loc[1, "close"] = invalid_close

    with pytest.raises(ValueError, match="Close prices must be finite"):
        compute_indicators(frame)