from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
PYTHON = sys.executable
STATE_MANAGER = REPO_ROOT / "scripts/tools/task_state_manager_v1.py"
RESUME_GUARD = REPO_ROOT / "scripts/guards/ns_task_resume_guard_v1.sh"
RUNNER = REPO_ROOT / "scripts/tools/mswea_runner_v2.py"


def _run(cmd: list[str], env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    return subprocess.run(
        cmd,
        cwd=REPO_ROOT,
        env=merged_env,
        text=True,
        capture_output=True,
        check=False,
    )


def test_task_state_manager_writes_execute_state_and_lock(tmp_path: Path) -> None:
    state_dir = tmp_path / "state"
    result = _run(
        [
            PYTHON,
            str(STATE_MANAGER),
            "--task-id",
            "NS-OPS-TASK-STATE-RESUME-001",
            "--set-step",
            "execute",
            "--state-dir",
            str(state_dir),
            "--job-id",
            "job-123",
            "--last-command",
            "pytest -q",
        ]
    )
    assert result.returncode == 0, result.stdout + result.stderr
    payload = json.loads((state_dir / "NS-OPS-TASK-STATE-RESUME-001.task_state.json").read_text(encoding="utf-8"))
    assert payload["state"] == "RUNNING"
    assert payload["current_step"] == "execute"
    assert payload["resume_required"] is True
    assert payload["wave_id"] == "W3"
    assert (state_dir / ".active_task").read_text(encoding="utf-8").strip() == "NS-OPS-TASK-STATE-RESUME-001"


def test_task_state_manager_rejects_active_task_mismatch(tmp_path: Path) -> None:
    state_dir = tmp_path / "state"
    state_dir.mkdir(parents=True, exist_ok=True)
    (state_dir / ".active_task").write_text("OTHER-TASK\n", encoding="utf-8")
    result = _run(
        [
            PYTHON,
            str(STATE_MANAGER),
            "--task-id",
            "NS-OPS-TASK-STATE-RESUME-001",
            "--set-step",
            "execute",
            "--state-dir",
            str(state_dir),
        ]
    )
    assert result.returncode != 0
    assert "ACTIVE_TASK_MISMATCH=1" in result.stdout
    assert "ACTIVE_TASK_ID=OTHER-TASK" in result.stdout


def test_resume_guard_emits_resume_required(tmp_path: Path) -> None:
    state_dir = tmp_path / "state"
    _run(
        [
            PYTHON,
            str(STATE_MANAGER),
            "--task-id",
            "NS-OPS-TASK-STATE-RESUME-001",
            "--set-step",
            "verify",
            "--state-dir",
            str(state_dir),
            "--state",
            "BLOCKED",
            "--task-status",
            "BLOCKED",
        ]
    )
    result = _run(
        [str(RESUME_GUARD), "--state-dir", str(state_dir)],
    )
    assert result.returncode == 2
    assert "RESUME_REQUIRED=1" in result.stdout
    assert "RESUME_TASK_ID=NS-OPS-TASK-STATE-RESUME-001" in result.stdout
    assert "RESUME_STEP=verify" in result.stdout


def test_runner_blocks_when_other_task_needs_resume(tmp_path: Path) -> None:
    state_dir = tmp_path / "state"
    _run(
        [
            PYTHON,
            str(STATE_MANAGER),
            "--task-id",
            "OTHER-TASK",
            "--set-step",
            "verify",
            "--state-dir",
            str(state_dir),
            "--state",
            "BLOCKED",
            "--task-status",
            "BLOCKED",
        ]
    )
    result = _run(
        [PYTHON, str(RUNNER), "--task-id", "NEW-TASK", "--guard-path", "scripts/guards/demo.sh"],
        env={
            "NS_ORCH_GATE_TOKEN": "orchestrator_v2",
            "NS_STATE_DIR_OVERRIDE": str(state_dir),
        },
    )
    assert result.returncode == 2
    assert "BLOCKED_BY_RESUME_REQUIRED=1" in result.stdout
    assert "RESUME_TASK_ID=OTHER-TASK" in result.stdout


def test_runner_allows_same_task_resume_and_clears_lock_on_pass(tmp_path: Path) -> None:
    state_dir = tmp_path / "state"
    guard = REPO_ROOT / "scripts/guards/ns_ops_task_state_resume_001_v1_run_all.sh"
    guard.write_text("#!/usr/bin/env bash\nset -euo pipefail\necho guard-ok\n", encoding="utf-8")
    guard.chmod(guard.stat().st_mode | stat.S_IXUSR)

    _run(
        [
            PYTHON,
            str(STATE_MANAGER),
            "--task-id",
            "NS-OPS-TASK-STATE-RESUME-001",
            "--set-step",
            "verify",
            "--state-dir",
            str(state_dir),
            "--state",
            "BLOCKED",
            "--task-status",
            "BLOCKED",
        ]
    )
    try:
        result = _run(
            [PYTHON, str(RUNNER), "--task-id", "NS-OPS-TASK-STATE-RESUME-001"],
            env={
                "NS_ORCH_GATE_TOKEN": "orchestrator_v2",
                "NS_STATE_DIR_OVERRIDE": str(state_dir),
            },
        )
        assert "BLOCKED_BY_RESUME_REQUIRED=1" not in result.stdout
        state_payload = json.loads((state_dir / "NS-OPS-TASK-STATE-RESUME-001.task_state.json").read_text(encoding="utf-8"))
        assert state_payload["current_step"] == "verify"
        assert state_payload["state"] in {"PASS", "BLOCKED", "FAIL"}
        if state_payload["state"] == "PASS":
            assert not (state_dir / ".active_task").exists()
    finally:
        guard.unlink(missing_ok=True)
