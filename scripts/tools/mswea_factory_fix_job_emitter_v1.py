#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Iterable, Optional


FIX_REASON_CODE = "CODEX_PASTE_REQUEST_FORBIDDEN"
FIX_INSTRUCTIONS = "rewrite response to comply with contracts; no paste; write files; rerun guard"
DEFAULT_REQUIRED_OUTPUTS = [
    "changes.cached.patch",
    "evidence.stdout",
    "status.json",
    "handoff.json",
]


def _canonical_json(payload: dict) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _hash_payload(payload: dict) -> str:
    return hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest()[:16]


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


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
    data = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    with open(tmp_path, "w", encoding="utf-8") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp_path, path)
    _fsync_dir(path.parent)


def _select_outbox(factory_root: Path) -> Path:
    fix_dir = factory_root / "decision_inbox" / "codex_fix_jobs"
    if fix_dir.exists():
        return fix_dir
    return factory_root / "decision_inbox" / "codex_jobs"


def _normalize_scope_lock(payload: dict) -> list[str]:
    for key in ("scope_lock", "scope_lock_paths"):
        value = payload.get(key)
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            return value
    return ["."]


def _normalize_required_outputs(payload: dict) -> list[str]:
    value = payload.get("required_outputs")
    if isinstance(value, list) and all(isinstance(item, str) for item in value):
        return value
    return DEFAULT_REQUIRED_OUTPUTS


def _build_job_packet(
    payload: dict, job_id: str, source_rel: Optional[str]
) -> Optional[dict]:
    task_id = str(payload.get("task_id", "")).strip()
    if not task_id:
        return None

    request_id = payload.get("request_id") or task_id

    input_payload = {
        "mode": payload.get("mode") or "TASKCARD_EXEC_IMPL",
        "scope_lock": _normalize_scope_lock(payload),
        "required_outputs": _normalize_required_outputs(payload),
        "fix_instructions": FIX_INSTRUCTIONS,
        "reason_code": payload.get("reason_code"),
    }
    if "fail_class" in payload:
        input_payload["fail_class"] = payload.get("fail_class")
    if source_rel:
        input_payload["source_result"] = source_rel

    job_packet = {
        "schema_version": "codex_job_packet_v1",
        "job_id": job_id,
        "task_id": task_id,
        "request_id": request_id,
        "status": "PENDING",
        "input": input_payload,
    }

    created_at = payload.get("created_at")
    if isinstance(created_at, str) and created_at:
        job_packet["created_at"] = created_at

    return job_packet


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory fix-job emitter v1")
    parser.add_argument("--factory-root", required=True, help="Factory root path.")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    fail_dir = factory_root / "decision_outbox" / "codex_results_fail"
    outbox_dir = _select_outbox(factory_root)

    result_files = sorted(fail_dir.glob("*.result.json")) if fail_dir.exists() else []

    written = 0
    skipped = 0
    for result_path in result_files:
        payload = _load_json(result_path)
        reason_code = payload.get("reason_code")
        if reason_code != FIX_REASON_CODE:
            skipped += 1
            continue
        intake_status = str(payload.get("intake_status", "")).upper()
        if intake_status and intake_status != "FAIL":
            skipped += 1
            continue

        source_rel = None
        try:
            source_rel = str(result_path.relative_to(factory_root))
        except ValueError:
            source_rel = str(result_path)

        fingerprint = {"source": source_rel, "payload": payload}
        job_id = _hash_payload(fingerprint)
        job_packet = _build_job_packet(payload, job_id, source_rel)
        if job_packet is None:
            skipped += 1
            continue

        target_path = outbox_dir / f"{job_id}.json"
        if target_path.exists():
            skipped += 1
            continue
        _atomic_write_json(target_path, job_packet)
        written += 1

    print("RESULT=PASS")
    print(f"FIX_JOBS_WRITTEN={written}")
    print(f"FIX_JOBS_SKIPPED={skipped}")
    print(f"OUTBOX_DIR={outbox_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
