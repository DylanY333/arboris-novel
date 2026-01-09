from __future__ import annotations

import json
from typing import Iterable
from pathlib import Path
from typing import Any, Dict, List

from tools.mswea.mswea_core.roadmap.dag_evaluator_v1 import evaluate_readiness
from tools.mswea.mswea_core.roadmap.snapshot_builder_v1 import build_snapshot
from tools.mswea.mswea_core.roadmap.task_ledger_v1 import write_event
from tools.mswea.mswea_core.roadmap.taskcard_parser_v1 import parse_taskcard


def _load_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _select_module_id(modules: List[Dict[str, Any]]) -> str:
    if not modules:
        raise ValueError("roadmap modules missing")
    module_id = modules[0].get("module_id")
    if not module_id:
        raise ValueError("roadmap module_id missing")
    return str(module_id)


def _extract_depends_on(path: Path) -> List[str]:
    depends_on: List[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.lower().startswith("depends_on:"):
            raw = stripped.split(":", 1)[1]
            depends_on = [item.strip() for item in raw.split(",") if item.strip()]
            break
    return depends_on


def _build_status_map(tasks: Iterable[Dict[str, Any]]) -> Dict[str, str]:
    status_map: Dict[str, str] = {}
    for task in tasks:
        if isinstance(task, dict) and task.get("task_id"):
            status_map[str(task.get("task_id"))] = str(task.get("status", "PLANNED"))
    return status_map


def register_taskcard(
    taskcard_path: str | Path,
    base_dir: str | Path | None = None,
) -> bool:
    base = Path(base_dir) if base_dir else Path.cwd()
    taskcard = parse_taskcard(taskcard_path)

    roadmap_path = base / "docs" / "mswea" / "roadmap" / "roadmap_v1.json"
    if not roadmap_path.is_file():
        raise ValueError("roadmap_v1.json missing")

    roadmap = _load_json(roadmap_path)
    tasks = roadmap.get("tasks", [])
    modules = roadmap.get("modules", [])
    if not isinstance(tasks, list) or not isinstance(modules, list):
        raise ValueError("roadmap schema invalid")

    for existing in tasks:
        if isinstance(existing, dict) and existing.get("task_id") == taskcard.task_id:
            build_snapshot(base_dir=base)
            return False

    module_id = _select_module_id(modules)
    depends_on = _extract_depends_on(Path(taskcard_path))
    new_task = {
        "task_id": taskcard.task_id,
        "module_id": module_id,
        "title": taskcard.title or taskcard.task_id,
        "description": "",
        "dependencies": [],
        "depends_on": depends_on,
        "status": "PLANNED",
    }
    tasks.append(new_task)
    tasks.sort(key=lambda item: str(item.get("task_id", "")))
    roadmap["tasks"] = tasks

    _write_json(roadmap_path, roadmap)

    status_map = _build_status_map(tasks)
    readiness = evaluate_readiness(tasks, status_map)
    locked = readiness["locked_tasks"]
    is_locked = taskcard.task_id in locked

    job_dir = base / "artifacts" / "mswea" / "tasks" / "taskcard-register"
    job_dir.mkdir(parents=True, exist_ok=True)
    write_event(
        job_dir=job_dir,
        task_id=taskcard.task_id,
        result="PASS",
        event_type="TASK_REGISTERED",
        refs=[str(Path(taskcard_path))],
        base_dir=base,
        notes="blocked_by_dag" if is_locked else "ready",
    )

    build_snapshot(base_dir=base)
    return True
