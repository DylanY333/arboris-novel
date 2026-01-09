import json
from pathlib import Path

from tools.mswea.mswea_core.roadmap.closeout_hook_advance_task_v1 import advance_task_status


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_closeout_auto_unlocks_downstream(tmp_path: Path) -> None:
    base = tmp_path
    roadmap = {
        "schema_version": "roadmap_v1",
        "modules": [{"module_id": "core", "name": "Core"}],
        "tasks": [
            {
                "task_id": "TASK-A",
                "module_id": "core",
                "title": "A",
                "status": "PLANNED",
            },
            {
                "task_id": "TASK-B",
                "module_id": "core",
                "title": "B",
                "status": "PLANNED",
                "depends_on": ["TASK-A"],
            },
        ],
    }
    _write(base / "docs" / "mswea" / "roadmap" / "roadmap_v1.json", roadmap)

    job_dir = base / "artifacts" / "mswea" / "tasks" / "job-1"
    closeout = {
        "schema_version": "closeout_v1",
        "job_id": "job-1",
        "task_id": "TASK-A",
        "result": "PASS",
    }
    _write(job_dir / "closeout" / "closeout.json", closeout)

    advance_task_status(job_dir, base_dir=base)

    updated = json.loads(
        (base / "docs" / "mswea" / "roadmap" / "roadmap_v1.json").read_text(encoding="utf-8")
    )
    status_map = {item["task_id"]: item["status"] for item in updated["tasks"]}
    assert status_map["TASK-A"] == "DONE"

    ledger = (base / "artifacts" / "mswea" / "roadmap" / "ledger_v1.jsonl").read_text(
        encoding="utf-8"
    )
    assert "TASK_AUTO_UNLOCKED" in ledger
    assert "auto_unlocked_by_dag" in ledger
