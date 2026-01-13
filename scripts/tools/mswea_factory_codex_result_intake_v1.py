#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Iterable, Optional


_GUARDS = {
    "mode": "mswea_factory_080_codex_mode_guard_v1_run_all.sh",
    "forbidden_path": "mswea_factory_081_forbidden_path_guard_v1_run_all.sh",
    "scope_lock": "mswea_factory_082_scope_lock_guard_v1_run_all.sh",
    "output_contract": "mswea_factory_083_output_contract_guard_v1_run_all.sh",
    "registry_isolation": "mswea_factory_084_registry_runtime_isolation_guard_v1_run_all.sh",
    "governance_batch": "mswea_factory_088_impl_001_v1_run_all.sh",
}


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=False)


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _ensure_text_file(factory_root: Path, job_id: str, label: str, text: str) -> Path:
    tmp_dir = factory_root / "artifacts" / "tmp" / "codex_results"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    path = tmp_dir / f"{job_id}_{label}.txt"
    path.write_text(text, encoding="utf-8")
    return path


def _guard_path(guards_root: Path, key: str) -> Path:
    return guards_root / _GUARDS[key]


def _guard_ok(guard_path: Path, args: list[str], cwd: Path) -> tuple[bool, str]:
    if not guard_path.exists():
        return False, f"GUARD_MISSING={guard_path}"
    result = _run(["bash", str(guard_path), *args], cwd)
    return result.returncode == 0, result.stdout


def _run_governance_bundle(repo_root: Path, guards_root: Path) -> Optional[str]:
    guard_path = _guard_path(guards_root, "governance_batch")
    ok, output = _guard_ok(guard_path, [], repo_root)
    if ok:
        return None
    if "GUARD_MISSING=" in output:
        return "guard_missing"
    return "governance_batch_fail"


def _run_task_guards(
    repo_root: Path, guards_root: Path, taskcard_path: Path, diff_path: Path, output_path: Path
) -> Optional[str]:
    guard_checks = [
        ("mode", [str(taskcard_path)], "taskcard_invalid"),
        ("forbidden_path", [str(diff_path)], "forbidden_path"),
        ("scope_lock", [str(taskcard_path), str(diff_path)], "scope_lock_violation"),
        ("output_contract", [str(output_path)], "output_contract_violation"),
        ("registry_isolation", [str(taskcard_path), str(diff_path)], "registry_runtime_violation"),
    ]

    for guard_key, args, reason_code in guard_checks:
        guard_path = _guard_path(guards_root, guard_key)
        ok, output = _guard_ok(guard_path, args, repo_root)
        if ok:
            continue
        if "GUARD_MISSING=" in output:
            return "guard_missing"
        if guard_key == "forbidden_path" and "FORBIDDEN_PATH=" in output:
            return "forbidden_path"
        return reason_code
    return None


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory codex result intake v1")
    parser.add_argument("--factory-root", required=True, help="Factory root path.")
    parser.add_argument(
        "--guards-root",
        default="scripts/guards",
        help="Directory containing codex guard scripts.",
    )
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    repo_root = Path.cwd()
    factory_root = Path(args.factory_root).expanduser().resolve()
    guards_root = Path(args.guards_root).expanduser().resolve()
    inbox_dir = factory_root / "decision_inbox" / "codex_results"
    pass_dir = factory_root / "decision_outbox" / "codex_results_pass"
    fail_dir = factory_root / "decision_outbox" / "codex_results_fail"

    result_files = sorted(inbox_dir.glob("*.result.json")) if inbox_dir.exists() else []
    if not result_files:
        print("RESULT=PASS")
        print("REASON_CODE=NO_RESULTS")
        print(f"RESULTS_FOUND=0")
        return 0

    governance_failure = _run_governance_bundle(repo_root, guards_root)

    passed = 0
    failed = 0

    for result_path in result_files:
        payload = json.loads(result_path.read_text(encoding="utf-8"))
        job_id = str(payload.get("job_id", ""))
        task_id = str(payload.get("task_id", ""))

        reason_code: Optional[str] = None
        if not job_id or not task_id:
            reason_code = "result_schema_invalid"

        taskcard_path = payload.get("taskcard_path")
        taskcard_text = payload.get("taskcard_text")
        if not reason_code:
            if isinstance(taskcard_path, str) and Path(taskcard_path).exists():
                taskcard_path = Path(taskcard_path)
            elif isinstance(taskcard_text, str):
                taskcard_path = _ensure_text_file(factory_root, job_id, "taskcard", taskcard_text)
            else:
                reason_code = "taskcard_missing"

        diff_path_value = payload.get("diff_path") or payload.get("format_patch_path")
        diff_path = None
        if not reason_code:
            if isinstance(diff_path_value, str) and Path(diff_path_value).exists():
                diff_path = Path(diff_path_value)
            else:
                reason_code = "diff_missing"

        output_path = None
        if not reason_code:
            output_path_value = payload.get("codex_output_path")
            output_text = payload.get("codex_output_text")
            if isinstance(output_path_value, str) and Path(output_path_value).exists():
                output_path = Path(output_path_value)
            elif isinstance(output_text, str):
                output_path = _ensure_text_file(factory_root, job_id, "output", output_text)
            else:
                reason_code = "output_missing"

        if not reason_code and governance_failure:
            reason_code = governance_failure

        if not reason_code and taskcard_path and diff_path and output_path:
            guard_failure = _run_task_guards(repo_root, guards_root, taskcard_path, diff_path, output_path)
            if guard_failure:
                reason_code = guard_failure

        if reason_code:
            payload["intake_status"] = "FAIL"
            payload["reason_code"] = reason_code
            destination = fail_dir / result_path.name
            _write_json(destination, payload)
            result_path.unlink(missing_ok=True)
            failed += 1
            continue

        payload["intake_status"] = "PASS"
        payload["reason_code"] = "OK"
        destination = pass_dir / result_path.name
        _write_json(destination, payload)
        result_path.unlink(missing_ok=True)
        passed += 1

    print("RESULT=PASS" if failed == 0 else "RESULT=FAIL")
    print("REASON_CODE=OK" if failed == 0 else "REASON_CODE=FAILURES_PRESENT")
    print(f"RESULTS_FOUND={len(result_files)}")
    print(f"RESULTS_PASS={passed}")
    print(f"RESULTS_FAIL={failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
