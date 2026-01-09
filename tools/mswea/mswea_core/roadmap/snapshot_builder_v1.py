from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List

from tools.mswea.mswea_core.roadmap.dag_evaluator_v1 import evaluate_readiness
from tools.mswea.mswea_core.roadmap.roadmap_loader_v1 import load_roadmap


@dataclass(frozen=True)
class SnapshotModule:
    module_id: str
    name: str
    done: int
    total: int


@dataclass(frozen=True)
class SnapshotTask:
    task_id: str
    module_id: str
    title: str
    status: str


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_ledger_lines(path: Path) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    events: List[Dict[str, Any]] = []
    for line in lines:
        if not line.strip():
            continue
        events.append(json.loads(line))
    return events


def _derive_status(events: Iterable[Dict[str, Any]]) -> str:
    last_event: Dict[str, Any] | None = None
    run_started = False
    finished = False

    for event in events:
        last_event = event
        event_type = event.get("event_type")
        if event_type == "RUN_STARTED":
            run_started = True
        if event_type in {"RUN_FINISHED", "CLOSEOUT_WRITTEN", "POLICY_PACK_WRITTEN"}:
            finished = True

    if last_event:
        if last_event.get("result") == "BLOCKED" or last_event.get("event_type") == "BLOCKED":
            return "BLOCKED"
        if (
            last_event.get("result") == "PASS"
            and last_event.get("event_type") == "CLOSEOUT_WRITTEN"
        ):
            return "DONE"

    if run_started and not finished:
        return "DOING"

    return "PLANNED"


def build_snapshot(
    base_dir: str | Path | None = None,
    generated_at: str | None = None,
) -> Dict[str, Any]:
    base = Path(base_dir) if base_dir else Path.cwd()
    roadmap_path = base / "docs" / "mswea" / "roadmap" / "roadmap_v1.json"
    ledger_path = base / "artifacts" / "mswea" / "roadmap" / "ledger_v1.jsonl"
    snapshot_json_path = base / "artifacts" / "mswea" / "roadmap" / "snapshot_v1.json"
    snapshot_md_path = base / "artifacts" / "mswea" / "roadmap" / "snapshot_v1.md"
    snapshot_json_path.parent.mkdir(parents=True, exist_ok=True)

    model = load_roadmap(roadmap_path)
    events = _read_ledger_lines(ledger_path)

    events_by_task: Dict[str, List[Dict[str, Any]]] = {}
    for event in events:
        task_id = event.get("task_id")
        if not task_id:
            continue
        events_by_task.setdefault(task_id, []).append(event)

    tasks: List[SnapshotTask] = []
    for task in model.tasks:
        status = _derive_status(events_by_task.get(task.task_id, []))
        tasks.append(
            SnapshotTask(
                task_id=task.task_id,
                module_id=task.module_id,
                title=task.title,
                status=status,
            )
        )

    tasks.sort(key=lambda item: (item.module_id, item.task_id))

    status_map = {task.task_id: task.status for task in tasks}
    readiness = evaluate_readiness(
        [
            {"task_id": task.task_id, "depends_on": task.depends_on or []}
            for task in model.tasks
        ],
        status_map,
    )
    ready_tasks = readiness["ready_tasks"]
    locked_tasks_count = len(readiness["locked_tasks"])

    modules: List[SnapshotModule] = []
    for module in model.modules:
        module_tasks = [task for task in tasks if task.module_id == module.module_id]
        done = sum(1 for task in module_tasks if task.status == "DONE")
        total = len(module_tasks)
        modules.append(
            SnapshotModule(
                module_id=module.module_id,
                name=module.name,
                done=done,
                total=total,
            )
        )

    modules.sort(key=lambda item: item.module_id)

    payload = {
        "schema_version": "snapshot_v1",
        "generated_at": generated_at or _now_iso(),
        "modules": [
            {
                "module_id": module.module_id,
                "name": module.name,
                "progress": {"done": module.done, "total": module.total},
            }
            for module in modules
        ],
        "tasks": [
            {
                "task_id": task.task_id,
                "module_id": task.module_id,
                "title": task.title,
                "status": task.status,
            }
            for task in tasks
        ],
        "ready_tasks": ready_tasks,
        "locked_tasks_count": locked_tasks_count,
    }

    snapshot_json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    lines = [
        "# Roadmap Snapshot v1",
        "",
        "## Modules",
        "",
        "module_id | name | done | total",
        "--- | --- | --- | ---",
    ]
    for module in modules:
        lines.append(f"{module.module_id} | {module.name} | {module.done} | {module.total}")

    lines.extend(["", "## Tasks", "", "task_id | module_id | title | status", "--- | --- | --- | ---"])
    for task in tasks:
        lines.append(f"{task.task_id} | {task.module_id} | {task.title} | {task.status}")

    lines.extend(["", "## Ready Tasks (Top 20)"])
    if ready_tasks:
        for task_id in ready_tasks:
            lines.append(f"- {task_id}")
    else:
        lines.append("- none")

    lines.append(f"Locked tasks count: {locked_tasks_count}")

    snapshot_md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    return payload
