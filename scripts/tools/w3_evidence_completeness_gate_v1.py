#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, List, Set, Tuple


RUN_TS_RE = re.compile(r"^\d{8}T\d{6}Z$")


def split_ids(raw: str) -> List[str]:
    if not raw.strip():
        return []
    parts = re.split(r"[,\s]+", raw.strip())
    return [p for p in parts if p]


def latest_run_dir(base: Path) -> Path | None:
    if not base.is_dir():
        return None
    runs = sorted([p for p in base.iterdir() if p.is_dir() and RUN_TS_RE.match(p.name)], key=lambda p: p.name)
    return runs[-1] if runs else None


def write_failure_receipt(
    root: Path,
    baseline_ts: str,
    failed_task_ids: List[str],
    missing_by_task: Dict[str, List[str]],
    evidence_source_by_task: Dict[str, str],
    checked_count: int,
    failed_count: int,
    skipped_count: int,
) -> Path:
    out_dir = root / "artifacts" / "w3_evidence_gate" / "failures"
    out_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    out = out_dir / f"{ts}.json"
    payload = {
        "gate_id": "w3_evidence_completeness_gate_v1",
        "ts_utc": ts,
        "failed_task_ids": failed_task_ids,
        "missing_files_by_task": missing_by_task,
        "evidence_source_by_task": evidence_source_by_task,
        "checked_count": checked_count,
        "failed_count": failed_count,
        "skipped_count": skipped_count,
        "reconcile_baseline_ts": baseline_ts,
    }
    out.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return out


def fail(reason: str, code: int = 2) -> int:
    print(f"RESULT=FAIL reason={reason}")
    return code


def parse_utc_token(value: str) -> datetime | None:
    try:
        return datetime.strptime(value, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc)
    except Exception:
        return None


def validate_human_patch_receipt(task_id: str, run: Path, patch_bytes: int) -> Tuple[bool, str]:
    receipt_path = run / "human_patch.receipt.json"
    if not receipt_path.is_file():
        return False, "no_receipt"
    try:
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    except Exception:
        return False, "invalid_receipt"
    if receipt.get("schema") != "w3_human_patch_receipt_v1":
        return False, "invalid_receipt"
    if receipt.get("ok") is not True:
        return False, "invalid_receipt"
    if receipt.get("task_id") != task_id:
        return False, "invalid_receipt"
    try:
        receipt_patch_bytes = int(receipt.get("patch_bytes") or 0)
    except Exception:
        return False, "invalid_receipt"
    if receipt_patch_bytes <= 0:
        return False, "invalid_receipt"
    if patch_bytes <= 0:
        return False, "no_patch"
    if patch_bytes != receipt_patch_bytes:
        return False, "invalid_receipt"

    exp = receipt.get("expires_at_utc")
    if exp:
        exp_dt = parse_utc_token(str(exp))
        if exp_dt is None:
            return False, "invalid_receipt"
        if datetime.now(timezone.utc) > exp_dt:
            return False, "expired"
    else:
        ts = receipt.get("ts_utc")
        if not ts:
            return False, "invalid_receipt"
        ts_dt = parse_utc_token(str(ts))
        if ts_dt is None:
            return False, "invalid_receipt"
        if datetime.now(timezone.utc) - ts_dt > timedelta(minutes=120):
            return False, "expired"
    return True, "ok"


def main() -> int:
    root = Path.cwd()
    report_path = root / "artifacts" / "reconcile" / "reconcile.report.json"
    if not report_path.is_file():
        return fail("reconcile_report_missing")

    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except Exception:
        return fail("reconcile_report_invalid_json")

    required = ["artifact_only", "wid_only", "registry_only", "evidence_complete", "stats", "details"]
    if any(k not in report for k in required):
        return fail("reconcile_report_missing_keys")

    details = report.get("details")
    if not isinstance(details, dict):
        return fail("reconcile_report_details_invalid")

    baseline_ts = str(report.get("stats", {}).get("baseline_ts", ""))
    l2b_root = root / "artifacts" / "w3_l2b"
    if not l2b_root.is_dir():
        return fail("w3_l2b_missing")

    # Default: all executed task ids (runs > 0) from WF-008 report.
    candidates = sorted([tid for tid, d in details.items() if isinstance(d, dict) and int(d.get("runs", 0)) > 0])

    env_tasks = split_ids(os.environ.get("W3_EVIDENCE_GATE_TASKS", ""))
    if env_tasks:
        candidates = sorted(env_tasks)

    skip_set: Set[str] = set(split_ids(os.environ.get("W3_EVIDENCE_GATE_SKIP", "")))
    to_check = [tid for tid in candidates if tid not in skip_set]

    checked_count = 0
    skipped_count = len(candidates) - len(to_check)
    failed_task_ids: List[str] = []
    missing_by_task: Dict[str, List[str]] = {}
    evidence_source_by_task: Dict[str, str] = {}

    for tid in to_check:
        checked_count += 1
        run = latest_run_dir(l2b_root / tid)
        missing: List[str] = []
        patch_bytes = 0
        codex_exit = ""
        reasons: List[str] = []
        evidence_source = "none"

        if run is None:
            missing.extend(
                [
                    "confirm.receipt.json",
                    "codex.exitcode.txt",
                    "codex.last_message.txt",
                    "proposed.patch",
                ]
            )
        else:
            confirm = run / "confirm.receipt.json"
            exitcode = run / "codex.exitcode.txt"
            last_message = run / "codex.last_message.txt"
            patch = run / "proposed.patch"
            human_receipt = run / "human_patch.receipt.json"
            if not confirm.is_file():
                missing.append("confirm.receipt.json")
            if not patch.is_file():
                missing.append("proposed.patch")
            else:
                patch_bytes = patch.stat().st_size
            if missing:
                evidence_source = "none"
            elif human_receipt.is_file():
                evidence_source = "human_patch"
                ok, reason = validate_human_patch_receipt(tid, run, patch_bytes)
                if not ok:
                    reasons.append(reason)
            else:
                evidence_source = "codex"
                if not exitcode.is_file():
                    missing.append("codex.exitcode.txt")
                if not last_message.is_file():
                    missing.append("codex.last_message.txt")
                if not missing:
                    codex_exit = exitcode.read_text(encoding="utf-8").strip()
                    if codex_exit != "0":
                        reasons.append(f"codex_exit_nonzero:{codex_exit or 'unknown'}")
                    if patch_bytes == 0:
                        reasons.append("empty_patch")

        evidence_source_by_task[tid] = evidence_source
        print(
            f"TASK_ID={tid} PATCH_BYTES={patch_bytes} CODEX_EXIT={codex_exit or 'UNKNOWN'} "
            f"EVIDENCE_SOURCE={evidence_source}"
        )
        if missing or reasons:
            failed_task_ids.append(tid)
            missing_by_task[tid] = missing + reasons
            print(f"TASK_FAIL={tid} reason={','.join(missing + reasons)}")

    failed_count = len(failed_task_ids)
    print(f"CHECKED_COUNT={checked_count}")
    print(f"FAILED_COUNT={failed_count}")
    print(f"SKIPPED_COUNT={skipped_count}")

    if checked_count == 0:
        receipt = write_failure_receipt(
            root=root,
            baseline_ts=baseline_ts,
            failed_task_ids=[],
            missing_by_task={"_global": ["checked_count_zero"]},
            evidence_source_by_task={},
            checked_count=checked_count,
            failed_count=1,
            skipped_count=skipped_count,
        )
        print(f"RECEIPT_PATH={receipt}")
        return fail("checked_count_zero")

    if failed_count > 0:
        receipt = write_failure_receipt(
            root=root,
            baseline_ts=baseline_ts,
            failed_task_ids=failed_task_ids,
            missing_by_task=missing_by_task,
            evidence_source_by_task=evidence_source_by_task,
            checked_count=checked_count,
            failed_count=failed_count,
            skipped_count=skipped_count,
        )
        print(f"RECEIPT_PATH={receipt}")
        return fail("evidence_incomplete")

    print("EVIDENCE_GATE=PASS")
    print("RESULT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
