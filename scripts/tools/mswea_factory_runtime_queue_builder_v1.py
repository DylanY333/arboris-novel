#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Optional


_PRIORITY_RE = re.compile(r"P(\d+)")


def _print_status(
    result: str,
    reason_code: str,
    input_path: str,
    output_path: str,
    total: int,
    emitted: int,
) -> None:
    print(f"RESULT={result}")
    print(f"REASON_CODE={reason_code}")
    print(f"INPUT_PATH={input_path}")
    print(f"OUTPUT_PATH={output_path}")
    print(f"CANDIDATES_TOTAL={total}")
    print(f"CANDIDATES_EMITTED={emitted}")


def _load_registry(path: Path) -> tuple[dict | None, str | None]:
    if not path.exists():
        return None, "RUNTIME_TASK_REGISTRY_MISSING"
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except json.JSONDecodeError:
        return None, "RUNTIME_TASK_REGISTRY_INVALID"


def _priority_rank(value: str) -> int:
    if not value:
        return 99
    match = _PRIORITY_RE.search(value)
    if not match:
        return 99
    try:
        return int(match.group(1))
    except ValueError:
        return 99


def _extract_deps(value: object) -> list[str]:
    if value is None:
        return []
    if isinstance(value, list):
        deps: list[str] = []
        for item in value:
            if isinstance(item, str):
                deps.append(item)
            elif isinstance(item, dict):
                task_id = item.get("task_id") or item.get("id")
                if isinstance(task_id, str) and task_id:
                    deps.append(task_id)
        return deps
    if isinstance(value, dict):
        task_id = value.get("task_id") or value.get("id")
        if isinstance(task_id, str) and task_id:
            return [task_id]
    return []


def _extract_executable(task: dict) -> bool:
    if "executable" in task:
        return bool(task.get("executable"))
    if isinstance(task.get("execution_policy"), dict):
        return bool(task["execution_policy"].get("executable", False))
    return False


def _normalize_task(task: dict, fallback_priority: str) -> Optional[dict]:
    task_id = task.get("task_id") or task.get("id")
    if not isinstance(task_id, str) or not task_id:
        return None

    status = str(task.get("status", "PLANNED")).upper()
    if status != "PLANNED":
        return None

    candidate = {
        "task_id": task_id,
        "status": status,
        "phase": str(task.get("phase") or task.get("stage") or ""),
        "priority": str(task.get("priority") or fallback_priority or ""),
        "deps": _extract_deps(task.get("deps") or task.get("dependencies")),
        "executable": _extract_executable(task),
    }
    if "scope_lock" in task:
        candidate["scope_lock"] = task.get("scope_lock")
    if "required_outputs" in task:
        candidate["required_outputs"] = task.get("required_outputs")
    if "mode" in task:
        candidate["mode"] = task.get("mode")
    return candidate


def _tasks_from_tracks(tracks: dict) -> list[dict]:
    tasks: list[dict] = []
    for track_name, task_ids in tracks.items():
        if not isinstance(task_ids, list):
            continue
        priority = ""
        if isinstance(track_name, str):
            match = _PRIORITY_RE.search(track_name)
            if match:
                priority = f"P{match.group(1)}"
        for task_id in task_ids:
            if not isinstance(task_id, str):
                continue
            tasks.append({"task_id": task_id, "status": "PLANNED", "priority": priority})
    return tasks


def _build_candidates(payload: dict) -> list[dict]:
    raw_tasks: list[dict] = []
    if isinstance(payload.get("tasks"), list):
        raw_tasks = payload.get("tasks", [])
    elif isinstance(payload.get("tracks"), dict):
        raw_tasks = _tasks_from_tracks(payload.get("tracks", {}))

    candidates: list[dict] = []
    for task in raw_tasks:
        if not isinstance(task, dict):
            continue
        fallback_priority = str(task.get("track") or "")
        candidate = _normalize_task(task, fallback_priority)
        if candidate:
            candidates.append(candidate)

    candidates.sort(key=lambda item: (_priority_rank(item.get("priority", "")), item.get("phase", ""), item["task_id"]))
    return candidates


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory runtime queue builder v1")
    parser.add_argument("--factory-root", required=True, help="Factory root path.")
    parser.add_argument("--next-batch-size", type=int, default=50, help="Emit at most N candidates. 0 disables truncation.")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    input_path = factory_root / "task_registry" / "overall_task_map_v2.json"
    output_path = factory_root / "task_registry" / "runtime_queue_v1.json"

    payload, error = _load_registry(input_path)
    if payload is None:
        _print_status("FAIL", error or "RUNTIME_TASK_REGISTRY_INVALID", str(input_path), str(output_path), 0, 0)
        return 2 if error == "RUNTIME_TASK_REGISTRY_MISSING" else 1

    candidates = _build_candidates(payload)
    total = len(candidates)
    batch_size = args.next_batch_size
    if batch_size > 0:
        candidates = candidates[:batch_size]

    runtime_payload = {
        "schema": "mswea_runtime_queue_v1",
        "source": "factory_runtime",
        "generated_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "derived_from": str(input_path),
        "next_batch_size": batch_size,
        "candidates": candidates,
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(runtime_payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    _print_status("PASS", "OK", str(input_path), str(output_path), total, len(candidates))
    return 0


if __name__ == "__main__":
    sys.exit(main())
