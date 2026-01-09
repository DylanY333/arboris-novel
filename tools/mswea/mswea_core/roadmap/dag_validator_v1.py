from __future__ import annotations

from typing import Any, Dict, List, Set


def validate_dag(roadmap: Dict[str, Any]) -> Dict[str, Any]:
    tasks = roadmap.get("tasks", [])
    task_ids = []
    for task in tasks:
        if isinstance(task, dict):
            task_id = task.get("task_id")
            if task_id:
                task_ids.append(str(task_id))
    task_set = set(task_ids)

    errors: List[str] = []
    for task in tasks:
        if not isinstance(task, dict):
            continue
        task_id = str(task.get("task_id", ""))
        deps = task.get("depends_on") or []
        if not isinstance(deps, list):
            continue
        for dep in deps:
            dep_id = str(dep)
            if dep_id == task_id:
                errors.append(f"SELF_DEPENDENCY:{task_id}")
            if dep_id not in task_set:
                errors.append(f"MISSING_DEP:{task_id}->{dep_id}")

    visited: Set[str] = set()
    stack: Set[str] = set()

    graph: Dict[str, List[str]] = {}
    for task in tasks:
        if not isinstance(task, dict):
            continue
        task_id = str(task.get("task_id", ""))
        deps = task.get("depends_on") or []
        if not isinstance(deps, list):
            deps = []
        graph[task_id] = [str(dep) for dep in deps]

    def visit(node: str, path: List[str]) -> None:
        if node in stack:
            cycle = "->".join(path + [node])
            errors.append(f"CYCLE:{cycle}")
            return
        if node in visited:
            return
        visited.add(node)
        stack.add(node)
        for dep in graph.get(node, []):
            visit(dep, path + [node])
        stack.remove(node)

    for task_id in sorted(task_set):
        visit(task_id, [])

    errors = sorted(set(errors))
    return {"ok": not errors, "errors": errors}
