from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from tools.mswea.mswea_core.roadmap.dag_evaluator_v1 import evaluate_readiness


def gate_task(task_id: str, tasks: List[Dict[str, Any]], status_map: Dict[str, str]) -> Dict[str, Any]:
    task_ids = {str(task.get("task_id", "")) for task in tasks if isinstance(task, dict)}
    if task_id not in task_ids:
        return {"result": "BLOCKED", "reason": "UNKNOWN_TASK", "missing_deps": []}

    readiness = evaluate_readiness(tasks, status_map)
    locked = readiness["locked_tasks"]
    if task_id in locked:
        return {
            "result": "BLOCKED",
            "reason": "MISSING_DEPS",
            "missing_deps": locked[task_id],
        }

    return {"result": "ALLOW", "reason": "READY", "missing_deps": []}


def gate_task_from_files(repo_root: str | Path, task_id: str) -> Dict[str, Any]:
    root = Path(repo_root)
    roadmap_path = root / "docs" / "mswea" / "roadmap" / "roadmap_v1.json"
    snapshot_path = root / "artifacts" / "mswea" / "roadmap" / "snapshot_v1.json"

    if not roadmap_path.is_file():
        return {"result": "BLOCKED", "reason": "ROADMAP_MISSING", "missing_deps": []}
    if not snapshot_path.is_file():
        return {"result": "BLOCKED", "reason": "SNAPSHOT_MISSING", "missing_deps": []}

    roadmap = json.loads(roadmap_path.read_text(encoding="utf-8"))
    snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    tasks = roadmap.get("tasks", [])
    status_map = {}
    for task in snapshot.get("tasks", []):
        if isinstance(task, dict) and task.get("task_id"):
            status_map[str(task.get("task_id"))] = str(task.get("status", ""))

    return gate_task(task_id, tasks, status_map)
