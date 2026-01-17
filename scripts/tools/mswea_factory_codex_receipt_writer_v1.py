#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Iterable, Optional

_JOB_PACKET_SCHEMA = "codex_job_packet_v1"
_RECEIPT_SCHEMA = "codex_cli_receipt_v1"
_JOB_STATUS_ENUM = {"PENDING", "RUNNING", "DONE", "FAIL", "RETRY", "DEAD"}
_RECEIPT_STATUS_ENUM = {"DONE", "FAIL"}
_RFC3339_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


class ReceiptError(RuntimeError):
    pass


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _is_non_empty_str(value: object) -> bool:
    return isinstance(value, str) and value.strip() != ""


def _validate_timestamp(label: str, value: object) -> str:
    if not _is_non_empty_str(value):
        raise ReceiptError(f"{label}_missing")
    if not _RFC3339_UTC_RE.match(value):
        raise ReceiptError(f"{label}_invalid_format")
    return str(value)


def _validate_job_packet(payload: dict) -> dict:
    if payload.get("schema_version") != _JOB_PACKET_SCHEMA:
        raise ReceiptError("job_packet_schema_invalid")
    for key in ("job_id", "task_id", "request_id", "status", "input"):
        if key not in payload:
            raise ReceiptError(f"job_packet_missing_{key}")
    for key in ("job_id", "task_id", "request_id"):
        if not _is_non_empty_str(payload.get(key)):
            raise ReceiptError(f"job_packet_invalid_{key}")
    status = payload.get("status")
    if status not in _JOB_STATUS_ENUM:
        raise ReceiptError("job_packet_status_invalid")
    if status != "RUNNING":
        raise ReceiptError("job_packet_status_not_running")
    input_payload = payload.get("input")
    if not isinstance(input_payload, dict):
        raise ReceiptError("job_packet_input_invalid")
    if not _is_non_empty_str(input_payload.get("mode")):
        raise ReceiptError("job_packet_input_mode_invalid")
    scope_lock = input_payload.get("scope_lock")
    if not isinstance(scope_lock, list) or not all(_is_non_empty_str(item) for item in scope_lock):
        raise ReceiptError("job_packet_input_scope_lock_invalid")
    required_outputs = input_payload.get("required_outputs")
    if not isinstance(required_outputs, list) or not all(
        _is_non_empty_str(item) for item in required_outputs
    ):
        raise ReceiptError("job_packet_input_required_outputs_invalid")
    return payload


def _validate_result(payload: dict) -> dict:
    status = payload.get("status")
    if status not in _RECEIPT_STATUS_ENUM:
        raise ReceiptError("result_status_invalid")

    exit_code = payload.get("exit_code")
    if not isinstance(exit_code, int):
        raise ReceiptError("result_exit_code_invalid")

    started_at = _validate_timestamp("started_at", payload.get("started_at"))
    finished_at = _validate_timestamp("finished_at", payload.get("finished_at"))

    artifacts = payload.get("artifacts")
    if not isinstance(artifacts, dict):
        raise ReceiptError("result_artifacts_invalid")
    stdout_path = artifacts.get("stdout")
    patch_path = artifacts.get("patch")
    if not _is_non_empty_str(stdout_path):
        raise ReceiptError("result_artifacts_stdout_missing")
    if not _is_non_empty_str(patch_path):
        raise ReceiptError("result_artifacts_patch_missing")

    reason_code = payload.get("reason_code")
    if status == "FAIL" and not _is_non_empty_str(reason_code):
        raise ReceiptError("result_reason_code_missing")

    retry = payload.get("retry")
    if retry is None:
        retry = {}
    if not isinstance(retry, dict):
        raise ReceiptError("result_retry_invalid")

    dead_letter = payload.get("dead_letter")
    if dead_letter is None:
        dead_letter = {}
    if not isinstance(dead_letter, dict):
        raise ReceiptError("result_dead_letter_invalid")

    return {
        "status": status,
        "exit_code": exit_code,
        "started_at": started_at,
        "finished_at": finished_at,
        "artifacts": {"stdout": str(stdout_path), "patch": str(patch_path)},
        "reason_code": reason_code,
        "retry": retry,
        "dead_letter": dead_letter,
    }


def _fsync_dir(path: Path) -> None:
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _atomic_write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(f".tmp.{path.name}")
    data = json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=True) + "\n"
    with open(tmp_path, "w", encoding="utf-8") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp_path, path)
    _fsync_dir(path.parent)


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory codex receipt writer v1")
    parser.add_argument("--factory-root", required=True, help="Factory root path.")
    parser.add_argument("--job-packet", required=True, help="Path to the codex job packet JSON.")
    parser.add_argument("--result-json", required=True, help="Path to the execution result JSON.")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    if not factory_root.exists():
        print("RESULT=FAIL")
        print("REASON_CODE=FACTORY_ROOT_MISSING")
        return 2

    try:
        job_packet = _validate_job_packet(_load_json(Path(args.job_packet)))
        result = _validate_result(_load_json(Path(args.result_json)))
    except (json.JSONDecodeError, OSError) as exc:
        print("RESULT=FAIL")
        print("REASON_CODE=INPUT_READ_ERROR")
        print(f"DETAIL={exc}")
        return 1
    except ReceiptError as exc:
        print("RESULT=FAIL")
        print(f"REASON_CODE={exc}")
        return 1

    receipt_payload = {
        "schema_version": _RECEIPT_SCHEMA,
        "job_id": job_packet["job_id"],
        "task_id": job_packet["task_id"],
        "request_id": job_packet["request_id"],
        "status": result["status"],
        "exit_code": result["exit_code"],
        "started_at": result["started_at"],
        "finished_at": result["finished_at"],
        "artifacts": result["artifacts"],
        "retry": result["retry"],
        "dead_letter": result["dead_letter"],
    }
    if result["status"] == "FAIL":
        receipt_payload["reason_code"] = result["reason_code"]

    receipt_dir = factory_root / "decision_outbox" / "receipts"
    receipt_path = receipt_dir / f"{job_packet['task_id']}.receipt.json"
    _atomic_write_json(receipt_path, receipt_payload)

    print("RESULT=PASS")
    print("REASON_CODE=OK")
    print(f"RECEIPT_PATH={receipt_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
