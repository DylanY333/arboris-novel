#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_TASK_ID = "FACTORY-102"
DEFAULT_REQUEST_ID = "REQ-FACTORY-102"
DEFAULT_MODE = "TASKCARD_EXEC_IMPL"
DEFAULT_REASON_CODE = "CODEX_PASTE_REQUEST_FORBIDDEN"
DEFAULT_FAIL_CLASS = "NO_PASTE_VIOLATION"
DEFAULT_CREATED_AT = "2025-01-15T12:30:00Z"
DEFAULT_STARTED_AT = "2025-01-15T12:31:00Z"
DEFAULT_FINISHED_AT = "2025-01-15T12:31:30Z"
DEFAULT_SCOPE_LOCK = ["docs/mswea/contracts/taskcard_renderer_ssot_v1.md"]
DEFAULT_REQUIRED_OUTPUTS = [
    "changes.cached.patch",
    "evidence.stdout",
    "status.json",
    "handoff.json",
]


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    data = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    path.write_text(data, encoding="utf-8")


def build_fail_result_payload(
    task_id: str = DEFAULT_TASK_ID,
    request_id: str = DEFAULT_REQUEST_ID,
    created_at: str = DEFAULT_CREATED_AT,
    reason_code: str = DEFAULT_REASON_CODE,
    fail_class: str = DEFAULT_FAIL_CLASS,
    mode: str = DEFAULT_MODE,
    scope_lock: Optional[List[str]] = None,
    required_outputs: Optional[List[str]] = None,
) -> Dict[str, Any]:
    return {
        "job_id": f"{task_id}-FAIL-INPUT",
        "task_id": task_id,
        "request_id": request_id,
        "intake_status": "FAIL",
        "reason_code": reason_code,
        "fail_class": fail_class,
        "mode": mode,
        "scope_lock": scope_lock or list(DEFAULT_SCOPE_LOCK),
        "required_outputs": required_outputs or list(DEFAULT_REQUIRED_OUTPUTS),
        "created_at": created_at,
    }


def build_retry_record_payload(
    job_id: str,
    task_id: str,
    attempt: int,
    max_retry: int,
    reason_code: str,
    receipt_path: str,
    job_packet_path: str,
    source_result_path: str,
) -> Dict[str, Any]:
    return {
        "schema_version": "codex_retry_record_v1",
        "job_id": job_id,
        "task_id": task_id,
        "attempt": attempt,
        "max_retry": max_retry,
        "reason_code": reason_code,
        "receipt_path": receipt_path,
        "job_packet_path": job_packet_path,
        "source_result_path": source_result_path,
    }


def build_dead_letter_record_payload(
    job_id: str,
    task_id: str,
    attempts: int,
    max_retry: int,
    reason_code: str,
    receipt_path: str,
    job_packet_path: str,
    source_result_path: str,
    dead_letter_path: str,
) -> Dict[str, Any]:
    return {
        "schema_version": "codex_dead_letter_record_v1",
        "job_id": job_id,
        "task_id": task_id,
        "attempts": attempts,
        "max_retry": max_retry,
        "reason_code": reason_code,
        "receipt_path": receipt_path,
        "job_packet_path": job_packet_path,
        "source_result_path": source_result_path,
        "dead_letter_path": dead_letter_path,
    }


def build_result_payload(
    status: str,
    exit_code: int,
    started_at: str,
    finished_at: str,
    stdout_path: str,
    patch_path: str,
    reason_code: str | None,
    retry: Dict[str, Any],
    dead_letter: Dict[str, Any],
) -> Dict[str, Any]:
    payload = {
        "status": status,
        "exit_code": exit_code,
        "started_at": started_at,
        "finished_at": finished_at,
        "artifacts": {"stdout": stdout_path, "patch": patch_path},
        "retry": retry,
        "dead_letter": dead_letter,
    }
    if reason_code:
        payload["reason_code"] = reason_code
    return payload


def write_fixture(path: Path, payload: Dict[str, Any]) -> None:
    _write_json(path, payload)


__all__ = [
    "DEFAULT_CREATED_AT",
    "DEFAULT_FAIL_CLASS",
    "DEFAULT_FINISHED_AT",
    "DEFAULT_MODE",
    "DEFAULT_REASON_CODE",
    "DEFAULT_REQUEST_ID",
    "DEFAULT_REQUIRED_OUTPUTS",
    "DEFAULT_SCOPE_LOCK",
    "DEFAULT_STARTED_AT",
    "DEFAULT_TASK_ID",
    "build_dead_letter_record_payload",
    "build_fail_result_payload",
    "build_result_payload",
    "build_retry_record_payload",
    "write_fixture",
]
