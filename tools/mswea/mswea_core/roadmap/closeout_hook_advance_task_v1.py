from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict

from tools.mswea.mswea_core.roadmap.snapshot_builder_v1 import build_snapshot
from tools.mswea.mswea_core.roadmap.task_ledger_v1 import write_event

STATUS_MAP = {
    "PASS": "DONE",
    "BLOCKED": "BLOCKED",
    "FAIL": "DOING",
    "ASSUMPTION_BREAK": "DOING",
}


def _read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def advance_task_status(job_dir: str | Path, base_dir: str | Path | None = None) -> None:
    job_path = Path(job_dir)
    closeout_path = job_path / "closeout" / "closeout.json"
    if not closeout_path.is_file():
        raise ValueError("closeout.json missing")

    closeout = _read_json(closeout_path)
    task_id = str(closeout.get("task_id", ""))
    result = str(closeout.get("result", "FAIL"))
    next_status = STATUS_MAP.get(result, "PLANNED")

    base = Path(base_dir) if base_dir else Path.cwd()
    roadmap_path = base / "docs" / "mswea" / "roadmap" / "roadmap_v1.json"
    if not roadmap_path.is_file():
        raise ValueError("roadmap_v1.json missing")

    roadmap = _read_json(roadmap_path)
    tasks = roadmap.get("tasks", [])
    if not isinstance(tasks, list):
        raise ValueError("roadmap tasks missing")

    updated = False
    for task in tasks:
        if isinstance(task, dict) and task.get("task_id") == task_id:
            task["status"] = next_status
            updated = True
            break

    if not updated:
        raise ValueError("task_id not in roadmap")

    tasks.sort(key=lambda item: str(item.get("task_id", "")))
    roadmap["tasks"] = tasks
    _write_json(roadmap_path, roadmap)

    ref_path = str(closeout_path.relative_to(base))
    write_event(
        job_dir=job_path,
        task_id=task_id,
        result=result,
        event_type="TASK_STATUS_UPDATED",
        refs=[ref_path],
        base_dir=base,
    )

    build_snapshot(base_dir=base)
