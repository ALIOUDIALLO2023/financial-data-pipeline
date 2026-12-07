import hashlib
import json
import os
import shutil
import subprocess
import sys

import pytest

import src.run_operational_pipeline as operational


def prepare_snapshot_files(root):
    for relative_path in operational.SNAPSHOT_FILES:
        path = root / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("sample", encoding="utf-8")
    (root / "reports" / "market_quality_latest.json").write_text(
        json.dumps({"rejected_rows": 0}), encoding="utf-8"
    )


def test_snapshot_preserves_files_and_manifest(tmp_path):
    project = tmp_path / "project"
    backup_root = tmp_path / "backups"
    prepare_snapshot_files(project)

    snapshot = operational.create_snapshot(project, backup_root)
    manifest = json.loads((snapshot / "manifest.json").read_text(encoding="utf-8"))

    assert (snapshot / "data" / "financial_data.duckdb").read_text() == "sample"
    assert len(manifest["files"]) == len(operational.SNAPSHOT_FILES)
    assert len(manifest["files"]["data/financial_data.duckdb"]) == 64


def test_snapshot_can_restore_files_matching_manifest(tmp_path):
    project = tmp_path / "project"
    prepare_snapshot_files(project)
    snapshot = operational.create_snapshot(project, tmp_path / "backups")
    manifest = json.loads((snapshot / "manifest.json").read_text(encoding="utf-8"))
    restored = tmp_path / "restored"

    for relative_path, expected_digest in manifest["files"].items():
        target = restored / relative_path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(snapshot / relative_path, target)
        assert hashlib.sha256(target.read_bytes()).hexdigest() == expected_digest
        assert target.read_bytes() == (project / relative_path).read_bytes()


def test_failed_snapshot_does_not_publish_partial_backup(tmp_path):
    project = tmp_path / "project"
    backup_root = tmp_path / "backups"
    prepare_snapshot_files(project)
    (project / "data" / "financial_data.duckdb").unlink()

    with pytest.raises(FileNotFoundError):
        operational.create_snapshot(project, backup_root)

    assert list(backup_root.iterdir()) == []


def test_snapshot_includes_current_quarantine(tmp_path):
    project = tmp_path / "project"
    prepare_snapshot_files(project)
    (project / "reports" / "market_quality_latest.json").write_text(
        json.dumps({"rejected_rows": 1}), encoding="utf-8"
    )
    rejected = project / "data" / "quarantine" / "daily_market_rejected.parquet"
    rejected.parent.mkdir(parents=True)
    rejected.write_text("rejected", encoding="utf-8")

    snapshot = operational.create_snapshot(project, tmp_path / "backups")

    assert (snapshot / "data" / "quarantine" / rejected.name).is_file()


def test_failure_alert_launches_windows_popup(monkeypatch):
    launched = {}
    monkeypatch.setattr(operational.sys, "platform", "win32")
    monkeypatch.setattr(operational.shutil, "which", lambda name: "powershell.exe")

    def fake_popen(command, **kwargs):
        launched["command"] = command
        launched["options"] = kwargs

    monkeypatch.setattr(operational.subprocess, "Popen", fake_popen)

    assert operational.send_failure_alert("pipeline") is True
    assert launched["command"][0] == "powershell.exe"
    assert "Echec du pipeline" in launched["command"][-1]
    assert "15" in launched["command"][-1]


def test_failure_alert_is_unavailable_outside_windows(monkeypatch):
    monkeypatch.setattr(operational.sys, "platform", "linux")

    assert operational.send_failure_alert("pipeline") is False


def test_pipeline_failure_skips_backup_and_sends_alert(monkeypatch, tmp_path):
    alerts = []
    monkeypatch.setattr(operational, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(operational.run_full_pipeline, "main", lambda: 1)
    monkeypatch.setattr(operational, "send_failure_alert", lambda stage: alerts.append(stage))

    assert operational.main() == 1
    assert alerts == ["pipeline"]
    assert not (tmp_path / "backups").exists()


def test_successful_pipeline_creates_snapshot(monkeypatch, tmp_path):
    prepare_snapshot_files(tmp_path)
    monkeypatch.setattr(operational, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(operational.run_full_pipeline, "main", lambda: 0)
    monkeypatch.delenv("PIPELINE_BACKUP_DIR", raising=False)

    assert operational.main() == 0
    snapshots = list((tmp_path / "backups").iterdir())
    assert len(snapshots) == 1
    assert (snapshots[0] / "manifest.json").is_file()


@pytest.mark.skipif(os.name != "nt", reason="Windows Task Scheduler is Windows-specific")
@pytest.mark.parametrize(
    ("mode", "task_name", "script_name"),
    [
        ("Pipeline", "FinancialDataPipeline", "run_operational_pipeline.py"),
        ("Sources", "FinancialDataSources", "check_sources.py"),
    ],
)
def test_task_registration_uses_expected_script_without_installing(mode, task_name, script_name):
    shell = shutil.which("powershell")
    if not shell:
        pytest.skip("Windows PowerShell is unavailable")
    script = operational.PROJECT_ROOT / "src" / "register_pipeline_task.ps1"
    command = """
function Get-ScheduledTask { param($TaskName, $ErrorAction) }
function New-ScheduledTaskAction { param($Execute, $Argument, $WorkingDirectory)
    return @{ execute = $Execute; argument = $Argument; workingDirectory = $WorkingDirectory }
}
function New-ScheduledTaskTrigger { param([switch]$Weekly, $DaysOfWeek, $At) return 'trigger' }
function New-ScheduledTaskSettingsSet { param($MultipleInstances) return 'settings' }
function New-ScheduledTaskPrincipal { param($UserId, $LogonType, $RunLevel)
    return @{ userId = $UserId; logonType = $LogonType; runLevel = $RunLevel }
}
function Register-ScheduledTask { param($TaskName, $Action, $Trigger, $Settings, $Principal, $Description)
    return @{ taskName = $TaskName; action = $Action; principal = $Principal } | ConvertTo-Json -Compress
}
& $env:TEST_TASK_SCRIPT -PythonPath $env:TEST_PYTHON_PATH -Mode $env:TEST_TASK_MODE -At '18:00'
"""
    environment = os.environ.copy()
    environment.update(
        TEST_TASK_SCRIPT=str(script), TEST_PYTHON_PATH=sys.executable, TEST_TASK_MODE=mode
    )
    result = subprocess.run(
        [shell, "-NoProfile", "-NonInteractive", "-Command", command],
        check=False,
        capture_output=True,
        text=True,
        env=environment,
    )
    assert result.returncode == 0, result.stderr
    registration = json.loads(result.stdout)
    assert registration["taskName"] == task_name
    assert registration["action"]["execute"] == sys.executable
    assert registration["action"]["argument"].endswith(script_name + '"')
    assert registration["principal"]["logonType"] == "Interactive"
    assert registration["principal"]["runLevel"] == "Limited"