#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, List, Optional


RunCommand = Callable[[List[str]], int]


def _read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _append_jsonl(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(payload, sort_keys=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def _collect_items(plan: Dict[str, Any]) -> List[Dict[str, Any]]:
    items = plan.get("global_top")
    if isinstance(items, list):
        return items
    items = plan.get("tasks")
    if isinstance(items, list):
        return items
    return []


def _resolve_guard_path(item: Dict[str, Any]) -> Optional[str]:
    if isinstance(item.get("guard_path"), str):
        return item["guard_path"]
    context = item.get("context")
    if isinstance(context, dict) and isinstance(context.get("guard_path"), str):
        return context["guard_path"]
    return None


def _resolve_dag_status(item: Dict[str, Any]) -> str:
    if isinstance(item.get("dag_status"), str):
        return item["dag_status"].upper()
    context = item.get("context")
    if isinstance(context, dict) and isinstance(context.get("dag_status"), str):
        return context["dag_status"].upper()
    if item.get("locked") is True:
        return "LOCKED"
    return "READY"


def _resolve_missing_deps(item: Dict[str, Any]) -> Optional[List[str]]:
    missing = item.get("missing_deps")
    if isinstance(missing, list):
        return missing
    context = item.get("context")
    if isinstance(context, dict) and isinstance(context.get("missing_deps"), list):
        return context["missing_deps"]
    return None


def _build_command(task_id: str, guard_path: Optional[str]) -> tuple[str, List[str]]:
    if guard_path:
        args = [
            "python3",
            "scripts/tools/mswea_runner_v2.py",
            "--guard-path",
            guard_path,
        ]
    else:
        args = [
            "python3",
            "scripts/tools/mswea_runner_v2.py",
            "--task-id",
            task_id,
        ]
    command = " ".join(shlex.quote(part) for part in args)
    return command, args


def _default_run(args: List[str]) -> int:
    return subprocess.run(args, check=False).returncode


def _resolve_mode(env: Dict[str, str]) -> str:
    if env.get("MSWEA_DISPATCH_PARALLEL") == "1":
        return "EXEC_PAR"
    if env.get("MSWEA_DISPATCH_EXEC") == "1":
        return "EXEC_SEQ"
    return "DRY_RUN"


def dispatch_exec(
    plan_path: Path,
    artifacts_root: Path,
    mode: str,
    max_parallel: int,
    run_command: RunCommand = _default_run,
) -> List[Dict[str, Any]]:
    plan = _read_json(plan_path) if plan_path.is_file() else {}
    items = _collect_items(plan)

    entries: List[Optional[Dict[str, Any]]] = []
    exec_items: List[tuple[int, str, List[str], str]] = []

    for item in items:
        task_id = str(item.get("task_id", "")).strip()
        if not task_id:
            continue
        guard_path = _resolve_guard_path(item)
        command_str, command_args = _build_command(task_id, guard_path)
        dag_status = _resolve_dag_status(item)
        missing_deps = _resolve_missing_deps(item)

        index = len(entries)
        entries.append(None)

        if dag_status == "LOCKED":
            entry = {
                "schema_version": "dispatch_audit_v1",
                "task_id": task_id,
                "mode": mode,
                "command": command_str,
                "exit_code": 0,
                "result": "BLOCKED",
                "reason": "MISSING_DEPS",
            }
            entries[index] = entry
            continue

        if mode == "DRY_RUN":
            entry = {
                "schema_version": "dispatch_audit_v1",
                "task_id": task_id,
                "mode": mode,
                "command": command_str,
                "exit_code": 0,
                "result": "PASS",
            }
            entries[index] = entry
            continue

        exec_items.append((index, task_id, command_args, command_str))

    if exec_items:
        if mode == "EXEC_SEQ":
            for index, task_id, command_args, command_str in exec_items:
                exit_code = run_command(command_args)
                entry = {
                    "schema_version": "dispatch_audit_v1",
                    "task_id": task_id,
                    "mode": mode,
                    "command": command_str,
                    "exit_code": exit_code,
                    "result": "PASS" if exit_code == 0 else "FAIL",
                }
                entries[index] = entry
        elif mode == "EXEC_PAR":
            max_workers = max(1, max_parallel)
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                results = list(
                    executor.map(lambda item: run_command(item[2]), exec_items)
                )
            for (index, task_id, _command_args, command_str), exit_code in zip(
                exec_items, results
            ):
                entry = {
                    "schema_version": "dispatch_audit_v1",
                    "task_id": task_id,
                    "mode": mode,
                    "command": command_str,
                    "exit_code": exit_code,
                    "result": "PASS" if exit_code == 0 else "FAIL",
                }
                entries[index] = entry

    audit_path = artifacts_root / "schedule" / "dispatch_audit_v1.jsonl"
    for entry in entries:
        if entry is not None:
            _append_jsonl(audit_path, entry)

    return [entry for entry in entries if entry is not None]


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA dispatch executor v2")
    parser.add_argument(
        "--plan",
        default=None,
        help="Path to dispatch_plan_v1.json (default: artifacts/mswea/schedule/dispatch_plan_v1.json)",
    )
    parser.add_argument("--max-parallel", type=int, default=2)
    parser.add_argument(
        "--artifacts-root",
        default=None,
        help="Artifacts root for mswea (default: artifacts/mswea)",
    )
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    env = dict(os.environ)
    artifacts_root = Path(
        args.artifacts_root
        or env.get("MSWEA_ARTIFACTS_ROOT", Path.cwd() / "artifacts" / "mswea")
    )
    plan_path = (
        Path(args.plan)
        if args.plan
        else artifacts_root / "schedule" / "dispatch_plan_v1.json"
    )
    mode = _resolve_mode(env)
    dispatch_exec(plan_path, artifacts_root, mode, args.max_parallel)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
