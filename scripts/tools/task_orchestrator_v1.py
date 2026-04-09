#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from scripts.tools.task_state_rebuild_from_evidence_v1 import rebuild_state_from_evidence


STEP_ORDER = ["claim", "execute", "verify", "evidence", "seal"]


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _canonicalize(payload: dict) -> dict:
    return {k: v for k, v in payload.items() if k != "updated_at"}


def _next_action_for_mismatch(existing: dict, rebuilt: dict) -> str:
    if existing.get("evidence_hash") != rebuilt.get("evidence_hash"):
        return "REGENERATE_EVIDENCE"
    if existing.get("step_hash") != rebuilt.get("step_hash"):
        return "REBUILD_STATE_ONLY"
    return "MANUAL_REVIEW"


def _write_summary(task_id: str, mode: str, decision: str, blocked_reason: str | None = None, next_action: str | None = None, resume_allowed: bool = False, next_allowed: bool = False) -> None:
    summary = {
        "task_id": task_id,
        "mode": mode,
        "decision": decision,
        "resume_allowed": resume_allowed,
        "next_allowed": next_allowed,
        "blocked_reason": blocked_reason,
        "next_action": next_action,
    }
    out_path = Path(tempfile.gettempdir()) / f"{task_id}_task_orchestrator_summary_v1.json"
    out_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _print_base(mode: str, task_id: str, decision: str) -> None:
    print(f"ORCH_MODE={mode}")
    print(f"ORCH_TASK_ID={task_id}")
    print(f"ORCH_DECISION={decision}")


def _validate_or_create_state(state_path: Path, task_id: str, proof: Path, run_json: Path, command_log: Path) -> tuple[dict, dict | None]:
    rebuilt = rebuild_state_from_evidence(task_id, proof, run_json, command_log)
    if not state_path.exists():
        state_path.parent.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps(rebuilt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        return rebuilt, None
    existing = _load_json(state_path)
    return rebuilt, existing


def _wave_ready(payload: dict) -> bool:
    return payload.get("wave_status") in {"READY", "COMPLETE"}


def _task_markers(proof: Path, command_log: Path) -> dict[str, str]:
    markers: dict[str, str] = {}
    for path in (command_log, proof):
        for line in path.read_text(encoding="utf-8").splitlines():
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            if key.isupper():
                markers[key] = value.strip()
    return markers


def _sync_env(task_id: str, mode: str, wave_status: str) -> dict[str, str]:
    env = os.environ.copy()
    env["NS_ORCH_GATE_TOKEN"] = "orchestrator_v2"
    env["NS_ORCH_TASK_ID"] = task_id
    env["NS_ORCH_MODE"] = mode
    env["NS_ORCH_WAVE_STATUS"] = wave_status
    return env


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Task Orchestrator v1 hardening control plane.")
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--state-json", required=True)
    parser.add_argument("--proof", required=True)
    parser.add_argument("--run-json", required=True)
    parser.add_argument("--command-log", required=True)
    parser.add_argument("--mode", choices=["check", "resume", "sync", "next"], required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    state_path = Path(args.state_json)
    proof = Path(args.proof)
    run_json = Path(args.run_json)
    command_log = Path(args.command_log)

    try:
        rebuilt, existing = _validate_or_create_state(state_path, args.task_id, proof, run_json, command_log)
    except Exception as exc:
        _print_base(args.mode, args.task_id, "blocked")
        print("BLOCKED_REASON=missing_or_invalid_evidence")
        print("NEXT_ACTION=REGENERATE_EVIDENCE")
        _write_summary(args.task_id, args.mode, "blocked", "missing_or_invalid_evidence", "REGENERATE_EVIDENCE")
        print(f"ERROR={exc}")
        return 1

    if existing is not None and _canonicalize(existing) != _canonicalize(rebuilt):
        next_action = _next_action_for_mismatch(existing, rebuilt)
        _print_base(args.mode, args.task_id, "blocked")
        print("BLOCKED_REASON=state_evidence_mismatch")
        print(f"NEXT_ACTION={next_action}")
        _write_summary(args.task_id, args.mode, "blocked", "state_evidence_mismatch", next_action)
        return 1

    state_payload = rebuilt if existing is None else existing
    markers = _task_markers(proof, command_log)
    task_status = markers.get("TASK_STATUS", "")

    if args.mode == "check":
        if state_payload.get("resume_required") and state_payload.get("current_step") != "seal":
            decision = "resume_required"
        elif state_payload.get("state") == "PASS" and task_status == "COMPLETE" and state_payload.get("current_step") == "seal":
            decision = "complete"
        else:
            decision = "in_progress"
        _print_base(args.mode, args.task_id, decision)
        _write_summary(args.task_id, args.mode, decision)
        return 0

    if args.mode == "resume":
        if state_payload.get("resume_required") and state_payload.get("current_step") != "seal":
            _print_base(args.mode, args.task_id, "resume_required")
            print("RESUME_ALLOWED=1")
            print(f"RESUME_STEP={state_payload.get('current_step', '')}")
            print("RESUME_ACTION=REPLAY_LAST_COMMAND")
            print(f"RESUME_COMMAND={state_payload.get('last_command', '')}")
            _write_summary(args.task_id, args.mode, "resume_required", resume_allowed=True)
            return 0
        _print_base(args.mode, args.task_id, "blocked")
        print("BLOCKED_REASON=resume_not_required")
        print("NEXT_ACTION=MANUAL_REVIEW")
        _write_summary(args.task_id, args.mode, "blocked", "resume_not_required", "MANUAL_REVIEW")
        return 1

    if not _wave_ready(state_payload):
        _print_base(args.mode, args.task_id, "blocked")
        print("BLOCKED_REASON=wave_gate_blocked")
        print("NEXT_ACTION=MANUAL_REVIEW")
        _write_summary(args.task_id, args.mode, "blocked", "wave_gate_blocked", "MANUAL_REVIEW")
        return 1

    if args.mode == "sync":
        sync_script = REPO_ROOT / "scripts/tools/task_state_to_plane_sync_v1.py"
        result = subprocess.run(
            [
                sys.executable,
                str(sync_script),
                "--task-id",
                args.task_id,
                "--state-json",
                str(state_path),
                "--proof",
                str(proof),
                "--run-json",
                str(run_json),
                "--command-log",
                str(command_log),
            ],
            text=True,
            capture_output=True,
            check=False,
            env=_sync_env(args.task_id, "sync", str(state_payload.get("wave_status", ""))),
        )
        _print_base(args.mode, args.task_id, "sync_allowed" if result.returncode == 0 else "blocked")
        sys.stdout.write(result.stdout)
        if result.stderr:
            sys.stderr.write(result.stderr)
        _write_summary(args.task_id, args.mode, "sync_allowed" if result.returncode == 0 else "blocked")
        return result.returncode

    if args.mode == "next":
        next_allowed = state_payload.get("state") == "PASS" and task_status == "COMPLETE" and state_payload.get("current_step") == "seal"
        _print_base(args.mode, args.task_id, "complete" if next_allowed else "blocked")
        print(f"NEXT_ALLOWED={1 if next_allowed else 0}")
        print(f"NEXT_REASON={'current_wave_complete' if next_allowed else 'wave_gate_blocked'}")
        _write_summary(args.task_id, args.mode, "complete" if next_allowed else "blocked", next_allowed=next_allowed)
        return 0 if next_allowed else 1

    _print_base(args.mode, args.task_id, "blocked")
    print("BLOCKED_REASON=unsupported_mode")
    print("NEXT_ACTION=MANUAL_REVIEW")
    _write_summary(args.task_id, args.mode, "blocked", "unsupported_mode", "MANUAL_REVIEW")
    return 1


if __name__ == "__main__":
    sys.exit(main())
