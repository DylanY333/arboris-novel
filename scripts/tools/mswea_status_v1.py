#!/usr/bin/env python3
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any, Dict, List

REPO_ROOT = os.path.abspath(os.getcwd())
sys.path.insert(0, REPO_ROOT)

from tools.mswea.mswea_core.roadmap.dag_evaluator_v1 import evaluate_readiness

def _read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _read_ledger(path: Path) -> List[Dict[str, Any]]:
    if not path.is_file():
        return []
    events: List[Dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        events.append(json.loads(line))
    return events


def _print_modules(snapshot: Dict[str, Any]) -> None:
    modules = snapshot.get("modules", [])
    print("Modules")
    print("module_id | done | total")
    print("--- | --- | ---")
    for module in modules:
        progress = module.get("progress", {})
        done = progress.get("done", 0)
        total = progress.get("total", 0)
        print(f"{module.get('module_id', '')} | {done} | {total}")


def _print_blocked(snapshot: Dict[str, Any], base_dir: Path) -> None:
    tasks = snapshot.get("tasks", [])
    blocked = [task for task in tasks if task.get("status") == "BLOCKED"]
    print("Blocked")
    if not blocked:
        print("- none")
        return
    for task in blocked:
        task_id = task.get("task_id", "")
        print(f"- {task_id}: {task.get('title', '')}")
        taskcard_path = base_dir / "docs" / "mswea" / "taskcards" / f"{task_id}.md"
        if taskcard_path.is_file():
            print(f"TASKCARD=docs/mswea/taskcards/{task_id}.md")


def _print_ledger(events: List[Dict[str, Any]]) -> None:
    print("Ledger")
    if not events:
        print("- no events")
        return
    for event in events[-10:]:
        print(
            f"- {event.get('event_type', '')} {event.get('result', '')} {event.get('task_id', '')}"
        )


def _print_ready(snapshot: Dict[str, Any]) -> None:
    ready = snapshot.get("ready_tasks", []) or []
    print("Next READY Top 5")
    if not ready:
        print("- none")
        return
    for task_id in ready[:5]:
        print(f"- {task_id}")


def _print_dag_status(snapshot: Dict[str, Any], base_dir: Path) -> None:
    roadmap_path = base_dir / "docs" / "mswea" / "roadmap" / "roadmap_v1.json"
    if not roadmap_path.is_file():
        print("DAG Status")
        print("MISSING_ROADMAP")
        return
    roadmap = _read_json(roadmap_path)
    tasks = roadmap.get("tasks", [])
    status_map = {}
    for task in snapshot.get("tasks", []):
        if isinstance(task, dict) and task.get("task_id"):
            status_map[str(task.get("task_id"))] = str(task.get("status", ""))

    readiness = evaluate_readiness(tasks, status_map)
    locked = readiness["locked_tasks"]
    ready = readiness["ready_tasks"]

    print("DAG Status")
    print(f"READY={len(ready)}")
    print(f"LOCKED={len(locked)}")
    for task_id in sorted(locked.keys()):
        missing = ",".join(locked[task_id])
        print(f"LOCKED {task_id} missing=[{missing}]")


def main() -> int:
    base_dir = Path(os.environ.get("MSWEA_BASE_DIR", Path.cwd()))
    snapshot_path = base_dir / "artifacts" / "mswea" / "roadmap" / "snapshot_v1.json"
    ledger_path = base_dir / "artifacts" / "mswea" / "roadmap" / "ledger_v1.jsonl"

    if not snapshot_path.is_file():
        print("Snapshot missing. Run snapshot builder.")
        return 0

    snapshot = _read_json(snapshot_path)
    events = _read_ledger(ledger_path)

    _print_modules(snapshot)
    print()
    _print_blocked(snapshot, base_dir)
    print()
    _print_ready(snapshot)
    print()
    _print_dag_status(snapshot, base_dir)
    print()
    _print_ledger(events)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
