import json
import subprocess
from pathlib import Path


def test_self_healthcheck_detects_violations(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    dashboards = factory_root / "dashboards"
    dashboards.mkdir(parents=True, exist_ok=True)
    log_entry = {
        "self_exec_gate": {
            "project_type": "SYSTEM",
            "approval": "MISSING",
            "apply_window": "CLOSED",
            "exec_allowed": "1",
        }
    }
    (dashboards / "daemon_log_v1.jsonl").write_text(
        json.dumps(log_entry) + "\n", encoding="utf-8"
    )

    result = subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_factory_self_healthcheck_v1.py",
            "--factory-root",
            str(factory_root),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "HEALTHCHECK_STATUS=FAIL" in result.stdout
    assert "VIOLATION=SYSTEM_UNAPPROVED_TASK" in result.stdout


def test_self_healthcheck_passes_without_violations(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    dashboards = factory_root / "dashboards"
    dashboards.mkdir(parents=True, exist_ok=True)
    log_entry = {
        "self_exec_gate": {
            "project_type": "SYSTEM",
            "approval": "APPROVED",
            "apply_window": "OPEN",
            "exec_allowed": "1",
        }
    }
    (dashboards / "daemon_log_v1.jsonl").write_text(
        json.dumps(log_entry) + "\n", encoding="utf-8"
    )

    result = subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_factory_self_healthcheck_v1.py",
            "--factory-root",
            str(factory_root),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert "HEALTHCHECK_STATUS=PASS" in result.stdout
