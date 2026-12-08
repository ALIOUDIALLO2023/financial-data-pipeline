import json

import pandas as pd
import pytest

import src.run_full_pipeline as pipeline
from src.load_assets import Asset


def market_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": [pd.Timestamp("2025-01-02", tz="UTC")],
            "symbol": ["RY.TO"],
            "name": ["Royal Bank"],
            "currency": ["CAD"],
            "source": ["yfinance"],
            "open": [100.0],
            "high": [102.0],
            "low": [99.0],
            "close": [101.0],
            "volume": [1000],
        }
    )


def fred_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "date": [pd.Timestamp("2025-01-02", tz="UTC")],
            "series_id": ["DGS10"],
            "value": [4.2],
            "source": ["FRED"],
        }
    )


def install_pipeline_mocks(monkeypatch, tmp_path, calls):
    raw_directory = tmp_path / "raw"
    processed_directory = tmp_path / "processed"
    quarantine_directory = tmp_path / "quarantine"
    fred_directory = raw_directory / "fred"

    monkeypatch.setattr(pipeline, "RAW_DATA_DIR", raw_directory)
    monkeypatch.setattr(pipeline, "PROCESSED_DATA_DIR", processed_directory)
    monkeypatch.setattr(pipeline, "QUARANTINE_DATA_DIR", quarantine_directory)
    monkeypatch.setattr(pipeline, "RAW_FRED_DIRECTORY", fred_directory)
    monkeypatch.setattr(pipeline, "REPORTS_DIR", tmp_path / "reports")
    monkeypatch.setattr(pipeline, "load_assets", lambda path: calls.append("assets") or [
        Asset("RY.TO", "Royal Bank", "CAD")
    ])

    def fake_fetch_assets(assets, start_date, end_date, raw_directory):
        calls.append("market")
        assert assets == [Asset("RY.TO", "Royal Bank", "CAD")]
        assert start_date == "2025-01-01"
        assert end_date == "2025-01-31"
        assert raw_directory == tmp_path / "raw"
        return market_frame()

    def fake_export_market_data(input_path):
        calls.append("validate_market")
        assert input_path == tmp_path / "raw" / "daily_market_raw.parquet"
        return market_frame(), pd.DataFrame()

    def fake_fred_ingestion(start_date, end_date):
        calls.append("fred")
        assert (start_date, end_date) == ("2025-01-01", "2025-01-31")
        return fred_frame()

    def fake_merge(market, fred):
        calls.append("merge")
        assert len(market) == 1
        assert len(fred) == 1
        merged = market.assign(
            series_id="DGS10",
            dgs10_value=4.2,
            fred_source="FRED",
        )
        return merged, processed_directory / "macro_market.parquet"

    def fake_compute_indicators(macro_market):
        calls.append("indicators")
        assert len(macro_market) == 1
        return macro_market.assign(simple_return=0.01)

    def fake_subprocess_run(command, cwd, check, timeout=None):
        calls.append(command[1])
        assert command[0].lower().endswith(("dbt.exe", "dbt"))
        assert command[1:] == [
            command[1],
            "--project-dir",
            "dbt_project",
            "--profiles-dir",
            "dbt_project",
        ]
        assert cwd == pipeline.PROJECT_ROOT
        assert check is True
        assert timeout is not None
        assert timeout > 0

    monkeypatch.setattr(pipeline, "fetch_assets", fake_fetch_assets)
    monkeypatch.setattr(pipeline, "export_market_data", fake_export_market_data)
    monkeypatch.setattr(pipeline, "run_fred_ingestion", fake_fred_ingestion)
    monkeypatch.setattr(pipeline, "export_macro_market", fake_merge)
    monkeypatch.setattr(pipeline, "compute_indicators", fake_compute_indicators)
    monkeypatch.setattr(pipeline.subprocess, "run", fake_subprocess_run)


def test_run_full_pipeline_executes_steps_in_order(monkeypatch, tmp_path):
    calls = []
    install_pipeline_mocks(monkeypatch, tmp_path, calls)

    result = pipeline.run_full_pipeline("2025-01-01", "2025-01-31")

    assert calls == [
        "assets",
        "market",
        "validate_market",
        "fred",
        "merge",
        "indicators",
        "debug",
        "build",
    ]
    assert result.market_rows == 1
    assert result.quarantined_rows == 0
    assert result.fred_rows == 1
    assert result.macro_market_rows == 1
    assert result.indicator_rows == 1
    assert (tmp_path / "processed" / "market_indicators.parquet").is_file()
    report_path = tmp_path / "reports" / "market_quality_latest.json"
    report = json.loads(report_path.read_text(encoding="utf-8"))
    assert report["valid_rows"] == 1
    assert report["requested_start_date"] == "2025-01-01"
    assert report_path in result.output_paths


def test_run_full_pipeline_stops_after_market_ingestion_failure(monkeypatch, tmp_path):
    calls = []
    install_pipeline_mocks(monkeypatch, tmp_path, calls)

    def fail_market(*args, **kwargs):
        calls.append("market")
        raise ConnectionError("network unavailable")

    monkeypatch.setattr(pipeline, "fetch_assets", fail_market)

    with pytest.raises(pipeline.PipelineStepError, match="Ingest market data.*network unavailable"):
        pipeline.run_full_pipeline("2025-01-01", "2025-01-31")

    assert calls == ["assets", "market"]


@pytest.mark.parametrize(
    ("function_name", "step_name", "call_name"),
    [
        ("export_market_data", "Validate and export market data", "validate_market"),
        ("run_fred_ingestion", "Ingest FRED data", "fred"),
        ("export_macro_market", "Merge market and FRED data", "merge"),
        ("compute_indicators", "Calculate financial indicators", "indicators"),
    ],
)
def test_run_full_pipeline_stops_after_stage_failure(
    monkeypatch,
    tmp_path,
    function_name,
    step_name,
    call_name,
):
    calls = []
    install_pipeline_mocks(monkeypatch, tmp_path, calls)

    def fail_stage(*args, **kwargs):
        calls.append(call_name)
        raise RuntimeError("simulated stage failure")

    monkeypatch.setattr(pipeline, function_name, fail_stage)

    with pytest.raises(pipeline.PipelineStepError, match=step_name):
        pipeline.run_full_pipeline("2025-01-01", "2025-01-31")

    assert calls[-1] == call_name
    assert "debug" not in calls
    assert "build" not in calls


@pytest.mark.parametrize(
    ("failed_command", "step_name"),
    [
        ("debug", "Run dbt debug"),
        ("build", "Build dbt models and tests"),
    ],
)
def test_run_full_pipeline_stops_after_dbt_failure(
    monkeypatch,
    tmp_path,
    failed_command,
    step_name,
):
    calls = []
    install_pipeline_mocks(monkeypatch, tmp_path, calls)

    def fail_dbt_debug(command, cwd, check, timeout=None):
        calls.append(command[1])
        assert timeout is not None
        assert timeout > 0
        if command[1] == failed_command:
            raise pipeline.subprocess.CalledProcessError(1, command)

    monkeypatch.setattr(pipeline.subprocess, "run", fail_dbt_debug)

    with pytest.raises(pipeline.PipelineStepError, match=step_name):
        pipeline.run_full_pipeline("2025-01-01", "2025-01-31")

    assert calls[-1] == failed_command


def test_run_full_pipeline_stops_after_dbt_timeout(
    monkeypatch,
    tmp_path,
):
    calls = []
    install_pipeline_mocks(monkeypatch, tmp_path, calls)

    def timeout_dbt(command, cwd, check, timeout=None):
        calls.append(command[1])
        raise pipeline.subprocess.TimeoutExpired(command, timeout)

    monkeypatch.setattr(pipeline.subprocess, "run", timeout_dbt)

    with pytest.raises(
        pipeline.PipelineStepError,
        match="Run dbt debug",
    ):
        pipeline.run_full_pipeline("2025-01-01", "2025-01-31")

    assert calls[-1] == "debug"
    assert "build" not in calls


def test_run_full_pipeline_repeated_run_overwrites_consistent_output(monkeypatch, tmp_path):
    calls = []
    install_pipeline_mocks(monkeypatch, tmp_path, calls)

    first_result = pipeline.run_full_pipeline("2025-01-01", "2025-01-31")
    first_output = pd.read_parquet(tmp_path / "processed" / "market_indicators.parquet")
    second_result = pipeline.run_full_pipeline("2025-01-01", "2025-01-31")
    second_output = pd.read_parquet(tmp_path / "processed" / "market_indicators.parquet")

    assert first_result.indicator_rows == second_result.indicator_rows == 1
    assert len(second_output) == 1
    assert not second_output.duplicated(["date", "symbol"]).any()
    pd.testing.assert_frame_equal(first_output, second_output)


def test_run_full_pipeline_rejects_invalid_date_range_before_ingestion(monkeypatch, tmp_path):
    calls = []
    install_pipeline_mocks(monkeypatch, tmp_path, calls)

    with pytest.raises(pipeline.PipelineStepError, match="Resolve and validate date range"):
        pipeline.run_full_pipeline("2025-02-01", "2025-01-01")

    assert calls == []


def test_main_returns_nonzero_and_reports_failed_step(monkeypatch, capsys, tmp_path):
    def fail_pipeline():
        raise pipeline.PipelineStepError("secret-value", step_name="Run dbt build")

    monkeypatch.setattr(pipeline, "run_full_pipeline", fail_pipeline)
    monkeypatch.setattr(pipeline, "REPORTS_DIR", tmp_path)

    exit_code = pipeline.main()
    log = (tmp_path / "pipeline.log").read_text(encoding="utf-8")

    assert exit_code == 1
    error_output = capsys.readouterr().err
    assert "Run dbt build" in error_output
    assert "secret-value" not in error_output
    assert "Pipeline failed" in log
    assert "secret-value" not in log


def test_main_prints_pipeline_summary(monkeypatch, capsys, tmp_path):
    result = pipeline.PipelineResult(
        market_rows=12,
        quarantined_rows=1,
        fred_rows=10,
        macro_market_rows=12,
        indicator_rows=12,
        output_paths=(tmp_path / "market_indicators.parquet",),
    )
    monkeypatch.setattr(pipeline, "run_full_pipeline", lambda: result)
    monkeypatch.setattr(pipeline, "REPORTS_DIR", tmp_path / "reports")

    exit_code = pipeline.main()
    output = capsys.readouterr().out

    assert exit_code == 0
    assert "market_rows=12" in output
    assert "quarantined_rows=1" in output
    assert f"output={tmp_path / 'market_indicators.parquet'}" in output


def test_main_logs_failing_step_without_sensitive_exception(monkeypatch, capsys, tmp_path):
    def fail_operation():
        raise RuntimeError("api-key-in-error")

    def fail_pipeline():
        return pipeline._run_step("Ingest FRED data", fail_operation)

    monkeypatch.setattr(pipeline, "run_full_pipeline", fail_pipeline)
    monkeypatch.setattr(pipeline, "REPORTS_DIR", tmp_path)

    assert pipeline.main() == 1
    error_output = capsys.readouterr().err
    log = (tmp_path / "pipeline.log").read_text(encoding="utf-8")
    assert "Ingest FRED data" in error_output
    assert "Step failed: Ingest FRED data; error type: RuntimeError" in log
    assert "api-key-in-error" not in error_output + log

def test_dbt_commands_have_time_limits(monkeypatch, tmp_path):
    calls = []
    timeouts = []
    install_pipeline_mocks(monkeypatch, tmp_path, calls)

    def fake_dbt(command, cwd, check, timeout=None):
        timeouts.append(timeout)

    monkeypatch.setattr(pipeline.subprocess, "run", fake_dbt)

    pipeline.run_full_pipeline("2025-01-01", "2025-01-31")

    assert len(timeouts) == 2
    assert all(timeout is not None and timeout > 0 for timeout in timeouts)