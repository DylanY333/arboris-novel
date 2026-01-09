from __future__ import annotations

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
