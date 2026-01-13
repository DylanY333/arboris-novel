#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, Optional


_PREFLIGHT_GUARD = "./scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh"


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _approval_entry(factory_root: Path, request_id: str, now_ts: str) -> Optional[dict]:
    approvals_dir = factory_root / "dashboards" / "approvals"
    if not approvals_dir.exists():
        return None
    approval_path = approvals_dir / f"{request_id}.json"
    candidates = [approval_path] if approval_path.exists() else list(approvals_dir.glob("*.json"))
    for path in candidates:
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        approval_id = str(payload.get("approval_id", ""))
        if approval_id and approval_id != request_id and path != approval_path:
            continue
        status = str(payload.get("status", "")).upper()
        if payload.get("approve") is True or status == "APPROVED":
            return {
                "approval_id": approval_id or request_id,
                "approved": True,
                "actor": payload.get("actor") or "unit_stub",
                "timestamp": payload.get("timestamp") or now_ts,
            }
    return None


def _write_conflict_packet(
    factory_root: Path,
    request_id: str,
    reason_code: str,
    conflict_files: Optional[list[str]] = None,
) -> None:
    """
    Unit-first stub conflict writer aligned with FACTORY-054:
    - Path: <FACTORY_ROOT>/decision_inbox/conflicts/<request_id>/conflict_packet.json
    - Keys: schema_version, request_id, reason_code, conflict_files
    """
    conflict_files = conflict_files or []
    packet_dir = factory_root / "decision_inbox" / "conflicts" / request_id
    packet_dir.mkdir(parents=True, exist_ok=True)

    payload = {
        "schema_version": "conflict_packet_v1",
        "request_id": request_id,
        "reason_code": reason_code,
        "conflict_files": conflict_files,
    }
    _write_json(packet_dir / "conflict_packet.json", payload)
    _write_json(packet_dir / "conflict_files.json", {"files": conflict_files})


#     Output path and schema are owned by 054:
# <FACTORY_ROOT>/decision_inbox/conflicts/<request_id>/conflict_packet.json
    tool_path = repo_root / "scripts" / "tools" / "mswea_factory_conflict_packet_v1.py"
    cmd = [
        "python3",
        str(tool_path),
        "--factory-root",
        str(factory_root),
        "--request-id",
        request_id,
        "--reason-code",
        reason_code,
    ]
    if diff_path is not None:
        cmd.extend(["--patch-path", str(diff_path)])
    for cf in conflict_files:
        cmd.extend(["--conflict-file", cf])

    subprocess.run(cmd, cwd=str(repo_root), capture_output=True, text=True, check=False)


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory seal request from codex result v1")
    parser.add_argument("--factory-root", required=True, help="Factory root path.")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    input_dir = factory_root / "decision_outbox" / "codex_results_pass"
    output_dir = factory_root / "decision_inbox" / "seal_requests"

    result_files = sorted(input_dir.glob("*.result.json")) if input_dir.exists() else []
    if not result_files:
        print("RESULT=PASS")
        print("REASON_CODE=NO_RESULTS")
        print("RESULTS_FOUND=0")
        return 0

    ready_written = 0
    skipped = 0
    failed = 0

    for result_path in result_files:
        payload = json.loads(result_path.read_text(encoding="utf-8"))
        task_id = str(payload.get("task_id", ""))
        job_id = str(payload.get("job_id", ""))
        apply_intent = bool(payload.get("apply_intent", False))
        diff_path_value = payload.get("diff_path") or payload.get("format_patch_path")
        diff_key = "diff_path" if payload.get("diff_path") else "format_patch_path"
        task_guard = payload.get("task_guard") or payload.get("task_guard_path")
        commit_message = payload.get("commit_message") or f"Apply codex result for {task_id}"
        now = datetime.now(timezone.utc)
        now_ts = now.isoformat().replace("+00:00", "Z")
        window_end = (now + timedelta(hours=24)).isoformat().replace("+00:00", "Z")

        if not task_id or not job_id or not task_guard:
            failed += 1
            fallback_path = Path(diff_path_value) if isinstance(diff_path_value, str) else None
            _write_conflict_packet(factory_root, task_id or "UNKNOWN", "result_schema_invalid")
            continue
        if not diff_path_value:
            failed += 1
            _write_conflict_packet(factory_root, task_id, "diff_missing")
            continue

        diff_path = Path(diff_path_value)
        if not diff_path.exists():
            failed += 1
            _write_conflict_packet(factory_root, task_id, "diff_missing")
            continue

        ready_path = output_dir / f"{task_id}.ready.json"
        if ready_path.exists():
            skipped += 1
            continue

        if not apply_intent:
            skipped += 1
            continue

        approval_entry = _approval_entry(factory_root, task_id, now_ts)
        if not approval_entry:
            failed += 1
            _write_conflict_packet(factory_root, task_id, "approval_missing")
            continue

        ready_payload = {
            "schema": "factory_seal_request_v1",
            "request_id": task_id,
            "status": "READY",
            "task_id": task_id,
            "job_id": job_id,
            "merge_chain": ["ci/finalized", "main"],
            "guards": [_PREFLIGHT_GUARD, str(task_guard)],
            "apply_window": {"start": now_ts, "end": window_end},
            "approvals": [approval_entry],
            "commit_message": commit_message,
            "source_refs": [{"type": diff_key, "path": str(diff_path)}],
        }
        _write_json(ready_path, ready_payload)
        ready_written += 1

    print("RESULT=PASS" if failed == 0 else "RESULT=FAIL")
    print("REASON_CODE=OK" if failed == 0 else "REASON_CODE=FAILURES_PRESENT")
    print(f"RESULTS_FOUND={len(result_files)}")
    print(f"READY_WRITTEN={ready_written}")
    print(f"SKIPPED={skipped}")
    print(f"FAILED={failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
