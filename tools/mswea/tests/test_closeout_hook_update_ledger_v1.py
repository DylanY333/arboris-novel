from pathlib import Path

import json

from tools.mswea.mswea_core.roadmap.closeout_hook_update_ledger_v1 import (
    update_roadmap_after_closeout,
)


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_update_after_closeout(tmp_path: Path) -> None:
    base_dir = tmp_path
    job_dir = base_dir / "artifacts" / "mswea" / "tasks" / "job-1"
    closeout_dir = job_dir / "closeout"

    closeout = {
        "schema_version": "closeout_v1",
        "job_id": "job-1",
        "task_id": "TASK-1",
        "result": "PASS",
    }
    _write(closeout_dir / "closeout.json", closeout)

    roadmap = {
        "schema_version": "roadmap_v1",
        "modules": [{"module_id": "core", "name": "Core"}],
        "tasks": [
            {
                "task_id": "TASK-1",
                "module_id": "core",
                "title": "Task 1",
            }
        ],
    }
    _write(base_dir / "docs" / "mswea" / "roadmap" / "roadmap_v1.json", roadmap)

    update_roadmap_after_closeout(job_dir=job_dir, base_dir=base_dir)

    ledger = base_dir / "artifacts" / "mswea" / "roadmap" / "ledger_v1.jsonl"
    snapshot = base_dir / "artifacts" / "mswea" / "roadmap" / "snapshot_v1.json"

    assert ledger.exists()
    assert snapshot.exists()

    lines = ledger.read_text(encoding="utf-8").splitlines()
    assert len(lines) == 1
    assert "CLOSEOUT_WRITTEN" in lines[0]

    snapshot_data = json.loads(snapshot.read_text(encoding="utf-8"))
    statuses = {task["task_id"]: task["status"] for task in snapshot_data["tasks"]}
    assert statuses["TASK-1"] == "DONE"
