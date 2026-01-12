#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import time
from pathlib import Path
from typing import Iterable, List, Optional, Tuple


REQUIRED_GUARD = "./scripts/guards/mswea_gov_preflight_entry_v1_run_all.sh"


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _append_audit(factory_root: Path, payload: dict) -> None:
    audit_path = factory_root / "artifacts" / "audit" / "seal_worker_v1.jsonl"
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    with audit_path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, sort_keys=True) + "\n")


def _write_receipt(factory_root: Path, request_id: str, payload: dict) -> None:
    receipts_dir = factory_root / "artifacts" / "receipts"
    receipts_dir.mkdir(parents=True, exist_ok=True)
    receipt_path = receipts_dir / f"{request_id}.json"
    receipt_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _validate_ready_payload(path: Path, payload: dict, repo_root: Path) -> Tuple[bool, str]:
    if payload.get("schema") != "factory_seal_request_v1":
        return False, "schema_invalid"
    request_id = str(payload.get("request_id", ""))
    if not request_id:
        return False, "schema_invalid"
    if path.stem != request_id:
        return False, "schema_invalid"
    git_station_root = str(payload.get("git_station_root", ""))
    if not Path(git_station_root).is_absolute():
        return False, "schema_invalid"
    merge_chain = payload.get("merge_chain", [])
    if not isinstance(merge_chain, list) or merge_chain != ["ci/finalized", "main"]:
        return False, "schema_invalid_branch_chain"
    guards = payload.get("guards", [])
    if not isinstance(guards, list) or REQUIRED_GUARD not in guards:
        return False, "schema_invalid"
    for guard in guards:
        if not isinstance(guard, str) or not guard.startswith("./scripts/guards/"):
            return False, "schema_invalid"
        if not (repo_root / guard.lstrip("./")).exists():
            return False, "schema_invalid_guard_path"
    return True, "ok"


def _run_command(args: List[str], cwd: Optional[Path] = None) -> Tuple[int, str]:
    result = subprocess.run(
        args,
        cwd=str(cwd) if cwd else None,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.returncode, result.stdout


def _run_doctor(repo_root: Path) -> Tuple[bool, str]:
    script = Path(__file__).resolve().parents[2] / "scripts" / "tools" / "mswea_gitstation_doctor_fix_v1.py"
    if not script.exists():
        return False, "doctor_missing"
    code, _ = _run_command(["python3", str(script), "--repo-root", str(repo_root)])
    return (code == 0), "doctor_ok" if code == 0 else "doctor_fail"


def _run_patch_policy(patch_path: Path) -> Tuple[bool, str]:
    script = Path(__file__).resolve().parents[2] / "scripts" / "tools" / "mswea_patch_delivery_policy_v1.py"
    if not script.exists():
        return False, "patch_policy_missing"
    code, _ = _run_command(["python3", str(script), "--patch-path", str(patch_path)])
    return (code == 0), "patch_policy_ok" if code == 0 else "patch_policy_fail"


def _apply_patch(repo_root: Path, patch_path: Path) -> Tuple[bool, str]:
    code, _ = _run_command(["git", "am", "-3", str(patch_path)], cwd=repo_root)
    return (code == 0), "patch_apply_ok" if code == 0 else "patch_apply_fail"


def _run_guards(repo_root: Path, guards: List[str]) -> Tuple[bool, str]:
    for guard in guards:
        code, _ = _run_command([guard], cwd=repo_root)
        if code != 0:
            return False, "guard_fail"
    return True, "guards_ok"


def _run_merge_chain(repo_root: Path, source_branch: str, merge_chain: List[str], tag: Optional[dict]) -> Tuple[bool, str]:
    code, _ = _run_command(["git", "checkout", source_branch], cwd=repo_root)
    if code != 0:
        return False, "checkout_fail"
    current = source_branch
    for target in merge_chain:
        code, _ = _run_command(["git", "checkout", target], cwd=repo_root)
        if code != 0:
            return False, "checkout_fail"
        code, _ = _run_command(["git", "merge", current], cwd=repo_root)
        if code != 0:
            return False, "merge_fail"
        current = target
    if tag:
        name = str(tag.get("name", ""))
        message = str(tag.get("message", ""))
        if name:
            code, _ = _run_command(["git", "tag", "-a", name, "-m", message], cwd=repo_root)
            if code != 0:
                return False, "tag_fail"
    return True, "seal_chain_ok"


def _move_ready(path: Path, dest_dir: Path) -> None:
    dest_dir.mkdir(parents=True, exist_ok=True)
    shutil.move(str(path), str(dest_dir / path.name))


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory seal worker v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--dry-run", action="store_true", default=False)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    repo_root = Path.cwd()

    ready_dir = factory_root / "decision_inbox" / "seal_requests"
    done_dir = factory_root / "decision_inbox" / "seal_requests_done"
    failed_dir = factory_root / "decision_inbox" / "seal_requests_failed"

    ready_files = sorted(ready_dir.glob("*.ready.json"))
    print(f"SEAL_WORKER_MODE={'DRY_RUN' if args.dry_run else 'RUN'}")
    print(f"READY_COUNT={len(ready_files)}")
    print("IDEMPOTENCY_KEY=request_id")
    print("DOCTOR_STEP=INVOKED")
    print("PATCH_POLICY_STEP=INVOKED")
    if args.dry_run:
        print("PATCH_APPLY_STEP=SKIPPED_DRY_RUN")
        print("GUARDS_STEP=SKIPPED_DRY_RUN")
        print("SEAL_CHAIN_STEP=SKIPPED_DRY_RUN")

    for path in ready_files:
        request_id = path.stem
        if (done_dir / f"{request_id}.ready.json").exists() or (failed_dir / f"{request_id}.ready.json").exists():
            _append_audit(factory_root, {"request_id": request_id, "timestamp": _now_iso(), "decision": "skipped", "reason_code": "idempotent_already_done"})
            continue

        payload = _load_json(path)
        ok, reason = _validate_ready_payload(path, payload, repo_root)
        if not ok:
            _append_audit(factory_root, {"request_id": request_id, "timestamp": _now_iso(), "decision": "rejected", "reason_code": reason})
            if not args.dry_run:
                _move_ready(path, failed_dir)
            continue

        git_station_root = Path(str(payload.get("git_station_root", ""))).expanduser().resolve()
        patch_path = factory_root / "artifacts" / "patches" / request_id / f"{request_id}.format.patch"
        if args.dry_run:
            continue

        doctor_ok, doctor_reason = _run_doctor(git_station_root)
        if not doctor_ok:
            _append_audit(factory_root, {"request_id": request_id, "timestamp": _now_iso(), "decision": "failed", "reason_code": doctor_reason})
            _move_ready(path, failed_dir)
            continue

        policy_ok, policy_reason = _run_patch_policy(patch_path)
        if not policy_ok:
            _append_audit(factory_root, {"request_id": request_id, "timestamp": _now_iso(), "decision": "failed", "reason_code": policy_reason})
            _move_ready(path, failed_dir)
            continue

        apply_ok, apply_reason = _apply_patch(git_station_root, patch_path)
        if not apply_ok:
            conflict_script = Path(__file__).resolve().parents[2] / "scripts" / "tools" / "mswea_factory_conflict_packet_v1.py"
            _run_command(
                [
                    "python3",
                    str(conflict_script),
                    "--factory-root",
                    str(factory_root),
                    "--request-id",
                    request_id,
                    "--reason-code",
                    "patch_apply_failed",
                    "--patch-path",
                    str(patch_path),
                ]
            )
            print("PATCH_APPLY_STEP=FAILED_CONFLICT_PACKET")
            _append_audit(factory_root, {"request_id": request_id, "timestamp": _now_iso(), "decision": "failed", "reason_code": apply_reason})
            _move_ready(path, failed_dir)
            continue

        guards_ok, guards_reason = _run_guards(git_station_root, payload.get("guards", []))
        if not guards_ok:
            _append_audit(factory_root, {"request_id": request_id, "timestamp": _now_iso(), "decision": "failed", "reason_code": guards_reason})
            _move_ready(path, failed_dir)
            continue

        chain_ok, chain_reason = _run_merge_chain(
            git_station_root,
            str(payload.get("source_branch", "task/next")),
            payload.get("merge_chain", []),
            payload.get("tag"),
        )
        if not chain_ok:
            _append_audit(factory_root, {"request_id": request_id, "timestamp": _now_iso(), "decision": "failed", "reason_code": chain_reason})
            _move_ready(path, failed_dir)
            continue

        receipt_payload = {
            "schema_version": "seal_worker_receipt_v1",
            "request_id": request_id,
            "timestamp": _now_iso(),
            "status": "done",
        }
        _write_receipt(factory_root, request_id, receipt_payload)
        _append_audit(factory_root, {"request_id": request_id, "timestamp": _now_iso(), "decision": "done", "reason_code": "ok"})
        _move_ready(path, done_dir)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
