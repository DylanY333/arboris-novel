from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Sequence


@dataclass(frozen=True)
class RoadmapModule:
    module_id: str
    name: str
    description: str | None = None


@dataclass(frozen=True)
class RoadmapTask:
    task_id: str
    module_id: str
    title: str
    description: str | None = None
    dependencies: Sequence[str] | None = None
    depends_on: Sequence[str] | None = None
    status: str | None = None


@dataclass(frozen=True)
class RoadmapModel:
    schema_version: str
    modules: List[RoadmapModule]
    tasks: List[RoadmapTask]


def _require_str(value: Any, field: str) -> str:
    if not isinstance(value, str) or not value:
        raise ValueError(f"{field} must be a non-empty string")
    return value


def _require_list(value: Any, field: str) -> list:
    if not isinstance(value, list):
        raise ValueError(f"{field} must be a list")
    return value


def load_roadmap(path: str | Path) -> RoadmapModel:
    """Load and normalize a roadmap_v1.json file."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    schema_version = _require_str(data.get("schema_version"), "schema_version")
    if schema_version != "roadmap_v1":
        raise ValueError("schema_version must be roadmap_v1")

    modules_raw = _require_list(data.get("modules"), "modules")
    tasks_raw = _require_list(data.get("tasks"), "tasks")

    modules: List[RoadmapModule] = []
    module_ids: set[str] = set()
    for module in modules_raw:
        if not isinstance(module, dict):
            raise ValueError("modules entries must be objects")
        module_id = _require_str(module.get("module_id"), "module_id")
        if module_id in module_ids:
            raise ValueError("module_id must be unique")
        module_ids.add(module_id)
        name = _require_str(module.get("name"), "name")
        description = module.get("description")
        if description is not None and not isinstance(description, str):
            raise ValueError("description must be a string if provided")
        modules.append(RoadmapModule(module_id=module_id, name=name, description=description))

    tasks: List[RoadmapTask] = []
    task_ids: set[str] = set()
    for task in tasks_raw:
        if not isinstance(task, dict):
            raise ValueError("tasks entries must be objects")
        task_id = _require_str(task.get("task_id"), "task_id")
        if task_id in task_ids:
            raise ValueError("task_id must be unique")
        task_ids.add(task_id)
        module_id = _require_str(task.get("module_id"), "module_id")
        if module_id not in module_ids:
            raise ValueError("module_id must reference a module")
        title = _require_str(task.get("title"), "title")
        description = task.get("description")
        if description is not None and not isinstance(description, str):
            raise ValueError("description must be a string if provided")
        dependencies = task.get("dependencies")
        if dependencies is not None:
            if not isinstance(dependencies, list) or not all(
                isinstance(dep, str) for dep in dependencies
            ):
                raise ValueError("dependencies must be a list of strings")
        depends_on = task.get("depends_on")
        if depends_on is not None:
            if not isinstance(depends_on, list) or not all(
                isinstance(dep, str) for dep in depends_on
            ):
                raise ValueError("depends_on must be a list of strings")
        status = task.get("status")
        if status is not None and not isinstance(status, str):
            raise ValueError("status must be a string if provided")
        tasks.append(
            RoadmapTask(
                task_id=task_id,
                module_id=module_id,
                title=title,
                description=description,
                dependencies=dependencies,
                depends_on=depends_on,
                status=status,
            )
        )

    modules.sort(key=lambda item: item.module_id)
    tasks.sort(key=lambda item: (item.module_id, item.task_id))

    return RoadmapModel(schema_version=schema_version, modules=modules, tasks=tasks)


def load_default_roadmap() -> RoadmapModel:
    root = Path(__file__).resolve().parents[4]
    roadmap_path = root / "docs" / "mswea" / "roadmap" / "roadmap_v1.json"
    return load_roadmap(roadmap_path)
