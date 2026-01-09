from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List


def _read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def build_queue(artifacts_root: str | Path, repo_root: str | Path) -> Dict[str, Any]:
    artifacts_path = Path(artifacts_root)
    repo_path = Path(repo_root)

    snapshot_path = artifacts_path / "mswea" / "roadmap" / "snapshot_v1.json"
    roadmap_path = repo_path / "docs" / "mswea" / "roadmap" / "roadmap_v1.json"

    snapshot = _read_json(snapshot_path) if snapshot_path.is_file() else {}
    roadmap = _read_json(roadmap_path) if roadmap_path.is_file() else {}

    module_by_task: Dict[str, str] = {}
    for task in roadmap.get("tasks", []):
        if isinstance(task, dict) and task.get("task_id") and task.get("module_id"):
            module_by_task[str(task["task_id"]) ] = str(task["module_id"])

    ready_set = set(snapshot.get("ready_tasks", []) or [])
    queues: Dict[str, List[str]] = {}

    for task_id in sorted(ready_set):
        module_id = module_by_task.get(task_id, "unknown")
        queues.setdefault(module_id, []).append(task_id)

    locked_count = snapshot.get("locked_tasks_count", 0)

    payload = {
        "schema_version": "queue_v1",
        "queues": {key: queues[key] for key in sorted(queues.keys())},
        "locked_count": locked_count,
    }

    output_path = artifacts_path / "mswea" / "schedule" / "queue_v1.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    return payload
