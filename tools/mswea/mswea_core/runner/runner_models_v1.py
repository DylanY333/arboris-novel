import json
import os
import uuid
from datetime import datetime, timezone

def utc_now_iso():
    return datetime.now(timezone.utc).isoformat()

def new_job_id():
    # UUID4 for deterministic format and uniqueness
    return uuid.uuid4().hex

def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def write_json(path, payload):
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, sort_keys=True)
        handle.write("\n")


def write_bytes(path, payload_bytes):
    with open(path, "wb") as handle:
        handle.write(payload_bytes)


def build_status(job_id, task_id, state, exit_code, started_at, finished_at, preflight=None):
    payload = {
        "job_id": job_id,
        "task_id": task_id or "",
        "state": state,
        "exit_code": exit_code,
        "started_at": started_at,
        "finished_at": finished_at,
    }
    if preflight is not None:
        payload["preflight"] = preflight
    return payload


def build_handoff(job_id, state, last_cmd, stdout_ref, patch_ref, blockers, next_steps):
    return {
        "job_id": job_id,
        "state": state,
        "last_cmd": last_cmd,
        "stdout_ref": stdout_ref,
        "patch_ref": patch_ref,
        "blockers": blockers or [],
        "next_steps": next_steps or [],
    }
