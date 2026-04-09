from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
PYTHON = sys.executable
SYNC = REPO_ROOT / "scripts/tools/task_state_to_plane_sync_v1.py"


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


def _write_paths(base_dir: Path, task_id: str, state_payload: dict, proof_lines: list[str], exit_code: int = 0) -> tuple[Path, Path, Path, Path]:
    state_path = base_dir / f"{task_id}.task_state.json"
    proof = base_dir / f"{task_id}_proof.md"
    run_json = base_dir / f"{task_id}_run.json"
    command_log = base_dir / f"{task_id}_command.log"
    state_path.write_text(json.dumps(state_payload, indent=2) + "\n", encoding="utf-8")
    proof.write_text("\n".join(proof_lines) + "\n", encoding="utf-8")
    run_json.write_text(json.dumps({"task_id": task_id, "job_id": "job-001", "exit_code": exit_code}, indent=2) + "\n", encoding="utf-8")
    command_log.write_text("\n".join(["python3 scripts/tools/mswea_runner_v2.py --task-id " + task_id, *proof_lines]) + "\n", encoding="utf-8")
    return state_path, proof, run_json, command_log


def _base_state(task_id: str, state: str, current_step: str, wave_status: str = "READY") -> dict:
    return {
        "task_id": task_id,
        "job_id": "job-001",
        "state": state,
        "current_step": current_step,
        "completed_steps": [],
        "last_command": "python3 scripts/tools/mswea_runner_v2.py",
        "step_hash": "step-hash",
        "evidence_hash": "evidence-hash",
        "artifact_dir": "/tmp/demo",
        "blocked_reason": "",
        "resume_required": current_step != "seal",
        "wave_id": "W4",
        "wave_status": wave_status,
        "updated_at": "2026-03-18T00:00:00+00:00",
    }


def test_sync_blocks_direct_cli_without_token(tmp_path: Path) -> None:
    task_id = "NS-OPS-PLANE-TASK-STATE-SYNC-001"
    state_path, proof, run_json, command_log = _write_paths(
        tmp_path,
        task_id,
        _base_state(task_id, "PASS", "seal"),
        ["TASK_STATUS=COMPLETE", "FINAL_STEP=seal", "EVIDENCE_STATUS=OK"],
    )
    result = _run(
        [
            PYTHON,
            str(SYNC),
            "--task-id",
            task_id,
            "--state-json",
            str(state_path),
            "--proof",
            str(proof),
            "--run-json",
            str(run_json),
            "--command-log",
            str(command_log),
        ]
    )
    assert result.returncode != 0
    assert "BLOCKED_BY_ORCHESTRATOR=1" in result.stdout


def test_sync_fails_closed_when_state_json_missing(tmp_path: Path) -> None:
    task_id = "NS-OPS-PLANE-TASK-STATE-SYNC-001"
    missing_state = tmp_path / "missing.task_state.json"
    _, proof, run_json, command_log = _write_paths(
        tmp_path,
        task_id,
        _base_state(task_id, "PASS", "seal"),
        ["TASK_STATUS=COMPLETE", "FINAL_STEP=seal", "EVIDENCE_STATUS=OK"],
    )
    result = _run(
        [
            PYTHON,
            str(SYNC),
            "--task-id",
            task_id,
            "--state-json",
            str(missing_state),
            "--proof",
            str(proof),
            "--run-json",
            str(run_json),
            "--command-log",
            str(command_log),
        ],
        env={
            "NS_ORCH_GATE_TOKEN": "orchestrator_v2",
            "NS_ORCH_TASK_ID": task_id,
            "NS_ORCH_MODE": "sync",
        },
    )
    assert result.returncode != 0
    assert "PLANE_SYNC_ERROR=missing_state_json" in result.stdout
    payload = json.loads(run_json.read_text(encoding="utf-8"))
    assert payload["plane_sync"]["ok"] is False
    assert payload["plane_sync"]["error"] == "missing_state_json"
    assert "PLANE_SYNC_OK=false" in proof.read_text(encoding="utf-8")


def test_sync_fails_closed_when_wave_not_ready(tmp_path: Path) -> None:
    task_id = "NS-OPS-PLANE-TASK-STATE-SYNC-001"
    state_path, proof, run_json, command_log = _write_paths(
        tmp_path,
        task_id,
        _base_state(task_id, "RUNNING", "execute", wave_status="LOCKED"),
        ["TASK_STATUS=BLOCKED", "FINAL_STEP=execute", "EVIDENCE_STATUS=OK"],
        exit_code=1,
    )
    result = _run(
        [
            PYTHON,
            str(SYNC),
            "--task-id",
            task_id,
            "--state-json",
            str(state_path),
            "--proof",
            str(proof),
            "--run-json",
            str(run_json),
            "--command-log",
            str(command_log),
        ],
        env={
            "NS_ORCH_GATE_TOKEN": "orchestrator_v2",
            "NS_ORCH_TASK_ID": task_id,
            "NS_ORCH_MODE": "sync",
        },
    )
    assert result.returncode != 0
    assert "WAVE_GATE_BLOCKED=1" in result.stdout
    payload = json.loads(run_json.read_text(encoding="utf-8"))
    assert payload["plane_sync"]["ok"] is False
    assert payload["plane_sync"]["error"] == "wave_gate_blocked"


def test_sync_maps_done_and_persists_hashes(tmp_path: Path) -> None:
    task_id = "NS-OPS-PLANE-TASK-STATE-SYNC-001"
    state_path, proof, run_json, command_log = _write_paths(
        tmp_path,
        task_id,
        _base_state(task_id, "PASS", "seal"),
        ["TASK_STATUS=COMPLETE", "FINAL_STEP=seal", "EVIDENCE_STATUS=OK"],
    )
    result = _run(
        [
            PYTHON,
            str(SYNC),
            "--task-id",
            task_id,
            "--state-json",
            str(state_path),
            "--proof",
            str(proof),
            "--run-json",
            str(run_json),
            "--command-log",
            str(command_log),
        ],
        env={
            "NS_ORCH_GATE_TOKEN": "orchestrator_v2",
            "NS_ORCH_TASK_ID": task_id,
            "NS_ORCH_MODE": "sync",
            "NS_PLANE_SYNC_TEST_MODE": "success",
        },
    )
    assert result.returncode == 0, result.stdout + result.stderr
    assert "PLANE_SYNC_STATE=Done" in result.stdout
    payload = json.loads(run_json.read_text(encoding="utf-8"))
    assert payload["plane_sync"]["ok"] is True
    assert payload["plane_sync"]["synced_state"] == "Done"
    assert payload["plane_sync"]["plane_state_before"] == "In Progress"
    assert payload["plane_sync"]["plane_state_after"] == "Done"
    assert payload["plane_sync"]["local_state_hash"]
    assert payload["plane_sync"]["evidence_hash"]


def test_sync_maps_in_review_and_reconcile_failure(tmp_path: Path) -> None:
    task_id = "NS-OPS-PLANE-TASK-STATE-SYNC-001"
    state_path, proof, run_json, command_log = _write_paths(
        tmp_path,
        task_id,
        _base_state(task_id, "NEEDS_REVIEW", "verify"),
        ["TASK_STATUS=COMPLETE", "FINAL_STEP=verify", "EVIDENCE_STATUS=OK"],
    )
    result = _run(
        [
            PYTHON,
            str(SYNC),
            "--task-id",
            task_id,
            "--state-json",
            str(state_path),
            "--proof",
            str(proof),
            "--run-json",
            str(run_json),
            "--command-log",
            str(command_log),
        ],
        env={
            "NS_ORCH_GATE_TOKEN": "orchestrator_v2",
            "NS_ORCH_TASK_ID": task_id,
            "NS_ORCH_MODE": "sync",
            "NS_PLANE_SYNC_TEST_MODE": "reconcile_mismatch",
        },
    )
    assert result.returncode != 0
    assert "PLANE_SYNC_OK=false" in result.stdout
    payload = json.loads(run_json.read_text(encoding="utf-8"))
    assert payload["plane_sync"]["ok"] is False
    assert payload["plane_sync"]["synced_state"] == "In Review"
    assert payload["plane_sync"]["error"] == "plane_local_reconcile_failed"
