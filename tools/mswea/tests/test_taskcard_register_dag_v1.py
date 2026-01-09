import json
from pathlib import Path

from tools.mswea.mswea_core.roadmap.taskcard_register_v1 import register_taskcard


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_register_taskcard_locked_by_dag(tmp_path: Path) -> None:
    base = tmp_path
    roadmap = {
        "schema_version": "roadmap_v1",
        "modules": [{"module_id": "core", "name": "Core"}],
        "tasks": [
            {"task_id": "DEP-1", "module_id": "core", "title": "Dep", "status": "PLANNED"}
        ],
    }
    _write(base / "docs" / "mswea" / "roadmap" / "roadmap_v1.json", roadmap)

    taskcard_path = base / "docs" / "mswea" / "taskcards" / "TASK-LOCK-1.md"
    taskcard_path.parent.mkdir(parents=True, exist_ok=True)
    taskcard_path.write_text(
        "# TASK-LOCK-1\nTitle: Locked Task\nDepends_On: DEP-1\n",
        encoding="utf-8",
    )

    register_taskcard(taskcard_path, base_dir=base)

    updated = json.loads(
        (base / "docs" / "mswea" / "roadmap" / "roadmap_v1.json").read_text(encoding="utf-8")
    )
    task = next(item for item in updated["tasks"] if item["task_id"] == "TASK-LOCK-1")
    assert task["depends_on"] == ["DEP-1"]

    ledger = base / "artifacts" / "mswea" / "roadmap" / "ledger_v1.jsonl"
    assert "blocked_by_dag" in ledger.read_text(encoding="utf-8")

    snapshot = json.loads(
        (base / "artifacts" / "mswea" / "roadmap" / "snapshot_v1.json").read_text(encoding="utf-8")
    )
    assert "TASK-LOCK-1" not in snapshot.get("ready_tasks", [])
    assert snapshot.get("locked_tasks_count", 0) >= 1
