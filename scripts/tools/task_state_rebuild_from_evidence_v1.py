#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
from pathlib import Path


STEP_ORDER = ["claim", "execute", "verify", "evidence", "seal"]
KEY_LINE_RE = re.compile(r"^([A-Z_]+)=(.*)$")
WAVE_FAMILY_MAP = [
    ("NS-OPS-TASK-ORCHESTRATOR-001-v2", "W0"),
    ("NS-OPS-TASK-STATE-RESUME-001", "W3"),
    ("NS-OPS-PLANE-TASK-STATE-SYNC-001", "W4"),
    ("NS-SKILL-TO-TASKCARD-001", "W5"),
    ("NS-OPS-AUTOMATION-HARDENING-001", "W6"),
]


def _utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def _atomic_write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(f".tmp.{path.name}")
    data = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    with open(tmp_path, "w", encoding="utf-8") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp_path, path)


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _parse_key_lines(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in text.splitlines():
        match = KEY_LINE_RE.match(line.strip())
        if match:
            out[match.group(1)] = match.group(2)
    return out


def _extract_last_command(command_log_text: str) -> str:
    for line in command_log_text.splitlines():
        stripped = line.strip()
        if stripped and not KEY_LINE_RE.match(stripped):
            return stripped
    return ""


def _state_from_markers(task_status: str, final_step: str, evidence_status: str, exit_code: int) -> str:
    if task_status == "BLOCKED":
        return "BLOCKED"
    if task_status == "COMPLETE" and final_step == "seal" and evidence_status == "OK" and exit_code == 0:
        return "PASS"
    if task_status == "COMPLETE" and final_step != "seal":
        return "NEEDS_REVIEW"
    if task_status == "COMPLETE" and exit_code != 0:
        return "FAIL"
    return "RUNNING"


def _derive_completed_steps(current_step: str) -> list[str]:
    if current_step not in STEP_ORDER:
        return []
    idx = STEP_ORDER.index(current_step)
    return STEP_ORDER[:idx]


def _derive_wave_id(task_id: str) -> str:
    upper = task_id.upper()
    if "NS-OPS-TASK-ORCHESTRATOR-001-V2" in upper:
        if "QA" in upper:
            return "W2"
        if "IMPL" in upper:
            return "W1"
        return "W0"
    for prefix, wave_id in WAVE_FAMILY_MAP[1:]:
        if task_id.startswith(prefix):
            return wave_id
    return "W0"


def _derive_wave_status(state: str, current_step: str, task_status: str) -> str:
    if state == "PASS" and current_step == "seal" and task_status == "COMPLETE":
        return "COMPLETE"
    return "READY"


def _hash_texts(*parts: str) -> str:
    digest = hashlib.sha256()
    for part in parts:
        digest.update(part.encode("utf-8"))
        digest.update(b"\0")
    return digest.hexdigest()


def rebuild_state_from_evidence(task_id: str, proof_path: Path, run_json_path: Path, command_log_path: Path) -> dict:
    proof_text = proof_path.read_text(encoding="utf-8")
    command_log_text = command_log_path.read_text(encoding="utf-8")
    proof_markers = _parse_key_lines(proof_text)
    log_markers = _parse_key_lines(command_log_text)
    markers = {**log_markers, **proof_markers}

    task_status = markers.get("TASK_STATUS", "").strip()
    final_step = markers.get("FINAL_STEP", "").strip()
    evidence_status = markers.get("EVIDENCE_STATUS", "").strip()
    if not task_status or not final_step or not evidence_status:
        raise ValueError("missing_required_evidence_markers")
    if final_step not in STEP_ORDER:
        raise ValueError("invalid_final_step")

    run_payload = _load_json(run_json_path)
    exit_code = int(run_payload.get("exit_code", 1))
    job_id = str(run_payload.get("job_id", "")).strip()
    last_command = _extract_last_command(command_log_text)
    evidence_hash = _hash_texts(proof_text, json.dumps(run_payload, sort_keys=True), command_log_text)
    step_hash = _hash_texts(last_command, final_step, task_status, task_id)
    state = _state_from_markers(task_status, final_step, evidence_status, exit_code)
    blocked_reason = "external_dependency" if task_status == "BLOCKED" else None
    resume_required = final_step != "seal"
    wave_id = _derive_wave_id(task_id)
    wave_status = _derive_wave_status(state, final_step, task_status)

    return {
        "task_id": task_id,
        "job_id": job_id,
        "state": state,
        "current_step": final_step,
        "completed_steps": _derive_completed_steps(final_step),
        "last_command": last_command,
        "step_hash": step_hash,
        "evidence_hash": evidence_hash,
        "artifact_dir": str(proof_path.parent),
        "blocked_reason": blocked_reason,
        "resume_required": resume_required,
        "wave_id": wave_id,
        "wave_status": wave_status,
        "updated_at": _utc_now(),
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rebuild task state from evidence triplet.")
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--proof", required=True)
    parser.add_argument("--run-json", required=True)
    parser.add_argument("--command-log", required=True)
    parser.add_argument("--out-state", required=True)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    try:
        payload = rebuild_state_from_evidence(
            task_id=args.task_id,
            proof_path=Path(args.proof),
            run_json_path=Path(args.run_json),
            command_log_path=Path(args.command_log),
        )
        _atomic_write_json(Path(args.out_state), payload)
    except Exception as exc:
        print(f"STATE_REBUILD_OK=false")
        print(f"ERROR={exc}")
        return 1

    print("STATE_REBUILD_OK=true")
    print(f"TASK_ID={payload['task_id']}")
    print(f"STATE={payload['state']}")
    print(f"CURRENT_STEP={payload['current_step']}")
    print(f"WAVE_ID={payload['wave_id']}")
    print(f"WAVE_STATUS={payload['wave_status']}")
    print(f"OUT_STATE={args.out_state}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
