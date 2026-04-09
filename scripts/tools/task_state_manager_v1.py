#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from scripts.tools.task_state_rebuild_from_evidence_v1 import (
    STEP_ORDER,
    _atomic_write_json,
    _derive_wave_id,
    _derive_wave_status,
    _hash_texts,
    _utc_now,
)


def _default_state_dir() -> Path:
    override = os.environ.get("NS_STATE_DIR_OVERRIDE", "").strip()
    if override:
        return Path(override)
    return REPO_ROOT / "artifacts" / "mswea" / "state"


def _state_file(task_id: str, state_dir: Path) -> Path:
    return state_dir / f"{task_id}.task_state.json"


def _active_task_file(state_dir: Path) -> Path:
    return state_dir / ".active_task"


def _load_existing(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _derive_completed_steps(current_step: str) -> list[str]:
    if current_step not in STEP_ORDER:
        return []
    index = STEP_ORDER.index(current_step)
    return STEP_ORDER[:index]


def _derive_state(current_step: str, explicit_state: str | None, task_status: str | None) -> str:
    if explicit_state:
        return explicit_state
    if task_status == "BLOCKED":
        return "BLOCKED"
    if current_step == "seal" and task_status == "COMPLETE":
        return "PASS"
    return "RUNNING"


def _derive_resume_required(current_step: str, state: str, explicit: bool | None) -> bool:
    if explicit is not None:
        return explicit
    if current_step == "seal" and state == "PASS":
        return False
    return True


def update_task_state(
    *,
    task_id: str,
    set_step: str,
    state_dir: Path | None = None,
    state: str | None = None,
    job_id: str | None = None,
    artifact_dir: str | None = None,
    last_command: str | None = None,
    blocked_reason: str | None = None,
    wave_id: str | None = None,
    wave_status: str | None = None,
    resume_required: bool | None = None,
    task_status: str | None = None,
) -> tuple[Path, dict]:
    if set_step not in STEP_ORDER:
        raise ValueError("invalid_step")

    state_dir = state_dir or _default_state_dir()
    state_dir.mkdir(parents=True, exist_ok=True)
    state_path = _state_file(task_id, state_dir)
    existing = _load_existing(state_path)

    derived_state = _derive_state(set_step, state, task_status)
    derived_resume_required = _derive_resume_required(set_step, derived_state, resume_required)
    resolved_wave_id = wave_id or existing.get("wave_id") or _derive_wave_id(task_id)
    resolved_wave_status = wave_status or existing.get("wave_status") or _derive_wave_status(
        derived_state,
        set_step,
        task_status or ("COMPLETE" if derived_state == "PASS" else ""),
    )
    resolved_job_id = job_id or existing.get("job_id", "")
    resolved_artifact_dir = artifact_dir or existing.get("artifact_dir", "")
    resolved_last_command = last_command or existing.get("last_command", "")
    resolved_blocked_reason = blocked_reason if blocked_reason is not None else existing.get("blocked_reason")
    step_hash = _hash_texts(resolved_last_command, set_step, task_id, derived_state)

    payload = {
        "task_id": task_id,
        "job_id": resolved_job_id,
        "state": derived_state,
        "current_step": set_step,
        "completed_steps": _derive_completed_steps(set_step),
        "last_command": resolved_last_command,
        "step_hash": step_hash,
        "evidence_hash": existing.get("evidence_hash", ""),
        "artifact_dir": resolved_artifact_dir,
        "blocked_reason": resolved_blocked_reason,
        "resume_required": derived_resume_required,
        "wave_id": resolved_wave_id,
        "wave_status": resolved_wave_status,
        "updated_at": _utc_now(),
    }

    active_task_file = _active_task_file(state_dir)
    if derived_resume_required:
        if active_task_file.exists():
            current_active = active_task_file.read_text(encoding="utf-8").strip()
            if current_active and current_active != task_id:
                raise RuntimeError(f"ACTIVE_TASK_MISMATCH:{current_active}")
        active_task_file.write_text(f"{task_id}\n", encoding="utf-8")
    else:
        if active_task_file.exists():
            current_active = active_task_file.read_text(encoding="utf-8").strip()
            if not current_active or current_active == task_id:
                active_task_file.unlink()

    _atomic_write_json(state_path, payload)
    return state_path, payload


def _parse_bool(value: str | None) -> bool | None:
    if value is None:
        return None
    normalized = value.strip().lower()
    if normalized in {"1", "true", "yes"}:
        return True
    if normalized in {"0", "false", "no"}:
        return False
    raise ValueError("invalid_boolean")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Write or update the task-state cache for resume alignment.")
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--set-step", required=True, choices=STEP_ORDER)
    parser.add_argument("--state-dir")
    parser.add_argument("--state")
    parser.add_argument("--job-id")
    parser.add_argument("--artifact-dir")
    parser.add_argument("--last-command")
    parser.add_argument("--blocked-reason")
    parser.add_argument("--wave-id")
    parser.add_argument("--wave-status")
    parser.add_argument("--resume-required")
    parser.add_argument("--task-status")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        state_path, payload = update_task_state(
            task_id=args.task_id,
            set_step=args.set_step,
            state_dir=Path(args.state_dir) if args.state_dir else None,
            state=args.state,
            job_id=args.job_id,
            artifact_dir=args.artifact_dir,
            last_command=args.last_command,
            blocked_reason=args.blocked_reason,
            wave_id=args.wave_id,
            wave_status=args.wave_status,
            resume_required=_parse_bool(args.resume_required),
            task_status=args.task_status,
        )
    except RuntimeError as exc:
        if str(exc).startswith("ACTIVE_TASK_MISMATCH:"):
            print("TASK_STATE_MANAGER_OK=false")
            print("ACTIVE_TASK_MISMATCH=1")
            print(f"ACTIVE_TASK_ID={str(exc).split(':', 1)[1]}")
            return 1
        print("TASK_STATE_MANAGER_OK=false")
        print(f"ERROR={exc}")
        return 1
    except Exception as exc:
        print("TASK_STATE_MANAGER_OK=false")
        print(f"ERROR={exc}")
        return 1

    print("TASK_STATE_MANAGER_OK=true")
    print(f"TASK_STATE_FILE={state_path}")
    print(f"STATE={payload['state']}")
    print(f"CURRENT_STEP={payload['current_step']}")
    print(f"RESUME_REQUIRED={str(bool(payload['resume_required'])).lower()}")
    print(f"WAVE_ID={payload['wave_id']}")
    print(f"WAVE_STATUS={payload['wave_status']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
