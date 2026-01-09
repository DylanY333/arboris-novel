from __future__ import annotations

from typing import Any, Dict, List


def evaluate_readiness(tasks: List[Dict[str, Any]], status_map: Dict[str, str]) -> Dict[str, Any]:
    ready_tasks: List[str] = []
    locked_tasks: Dict[str, List[str]] = {}

    for task in tasks:
        if not isinstance(task, dict):
            continue
        task_id = str(task.get("task_id", ""))
        deps = task.get("depends_on") or []
        if not isinstance(deps, list):
            deps = []
        missing = []
        for dep in deps:
            dep_id = str(dep)
            if status_map.get(dep_id) != "DONE":
                missing.append(dep_id)
        if missing:
            locked_tasks[task_id] = sorted(missing)
        else:
            ready_tasks.append(task_id)

    ready_tasks = sorted(ready_tasks)[:20]
    locked_tasks = {key: locked_tasks[key] for key in sorted(locked_tasks.keys())}
    return {"ready_tasks": ready_tasks, "locked_tasks": locked_tasks}
