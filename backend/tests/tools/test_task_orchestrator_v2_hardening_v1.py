from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[3]
PYTHON = sys.executable
ORCH = REPO_ROOT / "scripts/tools/task_orchestrator_v1.py"
REBUILD = REPO_ROOT / "scripts/tools/task_state_rebuild_from_evidence_v1.py"
RUNNER = REPO_ROOT / "scripts/tools/mswea_runner_v2.py"
SYNC = REPO_ROOT / "scripts/tools/task_state_to_plane_sync_v1.py"
GENERATOR = REPO_ROOT / "scripts/tools/ns_skill_to_taskcard_generator_v1.py"
EXECUTION_ORDER_DOC = REPO_ROOT / "docs/arch/control_plane_execution_order_v1.md"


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


def _write_evidence_triplet(base_dir: Path, task_id: str, task_status: str = "BLOCKED", final_step: str = "verify", exit_code: int = 1) -> tuple[Path, Path, Path]:
    proof = base_dir / f"{task_id}_proof.md"
    run_json = base_dir / f"{task_id}_run.json"
    command_log = base_dir / f"{task_id}_command.log"
    proof.write_text(
        "\n".join(
            [
                f"TASK_STATUS={task_status}",
                f"FINAL_STEP={final_step}",
                "EVIDENCE_STATUS=OK",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    run_json.write_text(
        json.dumps(
            {
                "task_id": task_id,
                "job_id": "job-001",
                "exit_code": exit_code,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    command_log.write_text(
        "\n".join(
            [
                "python3 scripts/tools/mswea_runner_v2.py --guard-path ./scripts/guards/demo.sh",
                f"TASK_STATUS={task_status}",
                f"FINAL_STEP={final_step}",
                "EVIDENCE_STATUS=OK",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return proof, run_json, command_log


def _rebuild_state(tmp_path: Path, task_id: str, proof: Path, run_json: Path, command_log: Path) -> Path:
    state_dir = tmp_path / "artifacts/mswea/state"
    state_dir.mkdir(parents=True, exist_ok=True)
    state_path = state_dir / f"{task_id}.task_state.json"
    result = _run(
        [
            PYTHON,
            str(REBUILD),
            "--task-id",
            task_id,
            "--proof",
            str(proof),
            "--run-json",
            str(run_json),
            "--command-log",
            str(command_log),
            "--out-state",
            str(state_path),
        ]
    )
    assert result.returncode == 0, result.stderr + result.stdout
    return state_path


def test_direct_runner_call_blocked_without_orchestrator_token() -> None:
    result = _run([PYTHON, str(RUNNER), "--guard-path", "./scripts/guards/demo.sh"])
    assert result.returncode != 0
    assert "BLOCKED_BY_ORCHESTRATOR=1" in result.stdout


def test_direct_sync_call_blocked_without_orchestrator_token(tmp_path: Path) -> None:
    task_id = "NS-OPS-TASK-STATE-RESUME-001"
    proof, run_json, command_log = _write_evidence_triplet(tmp_path, task_id)
    state_path = _rebuild_state(tmp_path, task_id, proof, run_json, command_log)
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


def test_direct_generator_call_blocked_without_orchestrator_token(tmp_path: Path) -> None:
    input_json = tmp_path / "docker_truth.json"
    out_json = tmp_path / "taskcard.json"
    out_md = tmp_path / "taskcard.md"
    input_json.write_text(
        json.dumps(
            {
                "schema": "docker_truth_audit_v1",
                "status": "conflicted",
                "target": "ns.prompt_engine",
                "gaps": ["docker prompt root mismatch"],
                "recommendations": ["align docker prompt roots"],
                "evidence": ["deploy/docker-compose.yml"],
            }
        )
        + "\n",
        encoding="utf-8",
    )
    result = _run(
        [
            PYTHON,
            str(GENERATOR),
            "--input-json",
            str(input_json),
            "--out-json",
            str(out_json),
            "--out-md",
            str(out_md),
        ]
    )
    assert result.returncode != 0
    assert "BLOCKED_BY_ORCHESTRATOR=1" in result.stdout


def test_evidence_rebuild_emits_hashes_and_wave_fields(tmp_path: Path) -> None:
    task_id = "NS-OPS-TASK-STATE-RESUME-001"
    proof, run_json, command_log = _write_evidence_triplet(tmp_path, task_id)
    state_path = _rebuild_state(tmp_path, task_id, proof, run_json, command_log)
    payload = json.loads(state_path.read_text(encoding="utf-8"))
    assert payload["task_id"] == task_id
    assert payload["step_hash"]
    assert payload["evidence_hash"]
    assert payload["wave_id"] == "W3"
    assert payload["wave_status"] == "READY"


def test_orchestrator_blocks_tampered_state_with_next_action(tmp_path: Path) -> None:
    task_id = "NS-OPS-TASK-STATE-RESUME-001"
    proof, run_json, command_log = _write_evidence_triplet(tmp_path, task_id)
    state_path = _rebuild_state(tmp_path, task_id, proof, run_json, command_log)
    payload = json.loads(state_path.read_text(encoding="utf-8"))
    payload["state"] = "PASS"
    state_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    result = _run(
        [
            PYTHON,
            str(ORCH),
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
            "--mode",
            "check",
        ],
        env={
            "NS_ORCH_GATE_TOKEN": "orchestrator_v2",
            "NS_ORCH_TASK_ID": task_id,
            "NS_ORCH_MODE": "check",
        },
    )
    assert result.returncode != 0
    assert "ORCH_DECISION=blocked" in result.stdout
    assert "BLOCKED_REASON=state_evidence_mismatch" in result.stdout
    assert "NEXT_ACTION=" in result.stdout


def test_orchestrator_resume_outputs_replay_command_without_execution(tmp_path: Path) -> None:
    task_id = "NS-OPS-TASK-STATE-RESUME-001"
    proof, run_json, command_log = _write_evidence_triplet(tmp_path, task_id)
    state_path = _rebuild_state(tmp_path, task_id, proof, run_json, command_log)
    result = _run(
        [
            PYTHON,
            str(ORCH),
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
            "--mode",
            "resume",
        ],
        env={
            "NS_ORCH_GATE_TOKEN": "orchestrator_v2",
            "NS_ORCH_TASK_ID": task_id,
            "NS_ORCH_MODE": "resume",
        },
    )
    assert result.returncode == 0, result.stderr + result.stdout
    assert "ORCH_MODE=resume" in result.stdout
    assert "ORCH_DECISION=resume_required" in result.stdout
    assert "RESUME_ALLOWED=1" in result.stdout
    assert "RESUME_ACTION=REPLAY_LAST_COMMAND" in result.stdout
    assert "RESUME_COMMAND=python3 scripts/tools/mswea_runner_v2.py --guard-path ./scripts/guards/demo.sh" in result.stdout


def test_wave_gate_blocks_sync_and_generator_until_ready(tmp_path: Path) -> None:
    task_id = "NS-OPS-PLANE-TASK-STATE-SYNC-001"
    proof, run_json, command_log = _write_evidence_triplet(tmp_path, task_id, task_status="COMPLETE", final_step="seal", exit_code=0)
    state_path = _rebuild_state(tmp_path, task_id, proof, run_json, command_log)
    payload = json.loads(state_path.read_text(encoding="utf-8"))
    payload["wave_status"] = "LOCKED"
    state_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    sync_result = _run(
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
    assert sync_result.returncode != 0
    assert "WAVE_GATE_BLOCKED=1" in sync_result.stdout

    report_json = tmp_path / "report.json"
    report_md = tmp_path / "report.md"
    report_json.write_text(
        json.dumps(
            {
                "schema": "pipeline_link_report_v1",
                "status": "partial",
                "target": "ns.data_ingest:novel_decomp",
                "gaps": ["missing_hop to api chain"],
                "recommendations": ["connect import route"],
                "evidence": ["backend/app/services/ingest/novel_decomp_engine.py"],
            }
        )
        + "\n",
        encoding="utf-8",
    )
    generator_result = _run(
        [
            PYTHON,
            str(GENERATOR),
            "--input-json",
            str(report_json),
            "--out-json",
            str(tmp_path / "taskcard.json"),
            "--out-md",
            str(report_md),
        ],
        env={
            "NS_ORCH_GATE_TOKEN": "orchestrator_v2",
            "NS_ORCH_TASK_ID": task_id,
            "NS_ORCH_MODE": "next",
            "NS_ORCH_WAVE_STATUS": "LOCKED",
        },
    )
    assert generator_result.returncode != 0
    assert "WAVE_GATE_BLOCKED=1" in generator_result.stdout


def test_sync_fails_when_plane_reconcile_hash_mismatches(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    task_id = "NS-OPS-PLANE-TASK-STATE-SYNC-001"
    proof, run_json, command_log = _write_evidence_triplet(tmp_path, task_id, task_status="COMPLETE", final_step="seal", exit_code=0)
    state_path = _rebuild_state(tmp_path, task_id, proof, run_json, command_log)
    monkeypatch.setenv("NS_ORCH_GATE_TOKEN", "orchestrator_v2")
    monkeypatch.setenv("NS_ORCH_TASK_ID", task_id)
    monkeypatch.setenv("NS_ORCH_MODE", "sync")
    monkeypatch.setenv("NS_PLANE_SYNC_TEST_MODE", "reconcile_mismatch")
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
    assert "PLANE_SYNC_OK=false" in result.stdout
    payload = json.loads(run_json.read_text(encoding="utf-8"))
    assert payload["plane_sync"]["ok"] is False
    assert payload["plane_sync"]["error"] == "plane_local_reconcile_failed"


def test_generator_outputs_dedupe_key_in_json_and_markdown(tmp_path: Path) -> None:
    input_json = tmp_path / "report.json"
    out_json = tmp_path / "taskcard.json"
    out_md = tmp_path / "taskcard.md"
    input_json.write_text(
        json.dumps(
            {
                "schema": "docker_truth_audit_v1",
                "status": "conflicted",
                "target": "ns.prompt_engine",
                "gaps": ["docker prompt root mismatch", "missing hotcore in image"],
                "recommendations": ["align docker prompt roots", "mount hotcore"],
                "evidence": ["deploy/docker-compose.yml", "deploy/Dockerfile"],
            }
        )
        + "\n",
        encoding="utf-8",
    )
    result = _run(
        [
            PYTHON,
            str(GENERATOR),
            "--input-json",
            str(input_json),
            "--out-json",
            str(out_json),
            "--out-md",
            str(out_md),
        ],
        env={
            "NS_ORCH_GATE_TOKEN": "orchestrator_v2",
            "NS_ORCH_TASK_ID": "NS-SKILL-TO-TASKCARD-001",
            "NS_ORCH_MODE": "next",
            "NS_ORCH_WAVE_STATUS": "READY",
        },
    )
    assert result.returncode == 0, result.stderr + result.stdout
    payload = json.loads(out_json.read_text(encoding="utf-8"))
    assert payload["dedupe_key"] == "ns.prompt_engine::truth_drift::ns.prompt_engine"
    markdown = out_md.read_text(encoding="utf-8")
    assert "dedupe_key: ns.prompt_engine::truth_drift::ns.prompt_engine" in markdown


def test_execution_order_doc_pins_single_follow_on_path() -> None:
    content = EXECUTION_ORDER_DOC.read_text(encoding="utf-8")
    assert "CURRENT_FAMILY=NS-OPS-AUTOMATION-HARDENING-001" in content
    assert "NEXT_LEGAL_STAGE=governed_mode_only" in content
    assert "NEXT_LEGAL_FAMILY=NONE" in content
    assert "unattended automation" in content
