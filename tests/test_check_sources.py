import json

import pandas as pd

import src.check_sources as sources
from src.load_assets import Asset


def test_source_checks_succeed_without_network(monkeypatch, capsys, tmp_path):
    frame = pd.DataFrame({"date": [pd.Timestamp("2025-01-02", tz="UTC")]})
    monkeypatch.setattr(sources, "load_assets", lambda path: [Asset("SPY", "SPY", "USD")])
    monkeypatch.setattr(sources, "fetch_market_history", lambda *args: frame)
    monkeypatch.setattr(sources, "fetch_fred_series", lambda *args: frame)
    monkeypatch.setattr(sources, "REPORTS_DIR", tmp_path)

    assert sources.main() == 0
    output = capsys.readouterr().out
    assert "source=yfinance status=ok" in output
    assert "source=FRED status=ok" in output
    report = json.loads((tmp_path / "source_health_latest.json").read_text(encoding="utf-8"))
    assert report["sources"]["FRED"]["latest_date"] == "2025-01-02"


def test_source_failure_does_not_expose_exception_and_checks_both(monkeypatch, capsys, tmp_path):
    calls = []
    alerts = []

    def fail_market(*args):
        raise RuntimeError("secret-value")

    def fred(*args):
        calls.append("fred")
        return pd.DataFrame({"date": [pd.Timestamp("2025-01-02", tz="UTC")]})

    monkeypatch.setattr(sources, "load_assets", lambda path: [Asset("SPY", "SPY", "USD")])
    monkeypatch.setattr(sources, "fetch_market_history", fail_market)
    monkeypatch.setattr(sources, "fetch_fred_series", fred)
    monkeypatch.setattr(sources, "send_failure_alert", lambda stage: alerts.append(stage) or True)
    monkeypatch.setattr(sources, "REPORTS_DIR", tmp_path)

    assert sources.main() == 1
    captured = capsys.readouterr()
    assert calls == ["fred"]
    assert alerts == ["source checks"]
    assert "source=yfinance status=failed error_type=RuntimeError" in captured.err
    assert "secret-value" not in captured.err
    assert "source=FRED status=ok" in captured.out
    assert "secret-value" not in (tmp_path / "source_health_latest.json").read_text()
    report = json.loads((tmp_path / "source_health_latest.json").read_text(encoding="utf-8"))
    assert report["alert_status"] == "launched"