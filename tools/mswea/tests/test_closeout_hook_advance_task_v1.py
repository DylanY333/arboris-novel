import json
from pathlib import Path

import pytest

from tools.mswea.mswea_core.roadmap.closeout_hook_advance_task_v1 import advance_task_status


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _setup_base(tmp_path: Path, task_status: str = "PLANNED") -> tuple[Path, Path]:
    base = tmp_path
    roadmap = {
        "schema_version": "roadmap_v1",
        "modules": [{"module_id": "core", "name": "Core"}],
        "tasks": [
            {
                "task_id": "TASK-1",
                "module_id": "core",
                "title": "Task 1",
                "status": task_status,
            }
        ],
    }
    _write(base / "docs" / "mswea" / "roadmap" / "roadmap_v1.json", roadmap)

    job_dir = base / "artifacts" / "mswea" / "tasks" / "job-1"
    closeout = {
        "schema_version": "closeout_v1",
        "job_id": "job-1",
        "task_id": "TASK-1",
        "result": "PASS",
    }
    _write(job_dir / "closeout" / "closeout.json", closeout)
    return base, job_dir


def _load_status(base: Path) -> str:
    data = json.loads(
        (base / "docs" / "mswea" / "roadmap" / "roadmap_v1.json").read_text(encoding="utf-8")
    )
    return data["tasks"][0]["status"]


def test_advance_task_status_pass(tmp_path: Path) -> None:
    base, job_dir = _setup_base(tmp_path)
    advance_task_status(job_dir, base_dir=base)
    assert _load_status(base) == "DONE"


def test_advance_task_status_blocked(tmp_path: Path) -> None:
    base, job_dir = _setup_base(tmp_path)
    closeout_path = job_dir / "closeout" / "closeout.json"
    payload = json.loads(closeout_path.read_text(encoding="utf-8"))
    payload["result"] = "BLOCKED"
    closeout_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    advance_task_status(job_dir, base_dir=base)
    assert _load_status(base) == "BLOCKED"


def test_advance_task_status_fail(tmp_path: Path) -> None:
    base, job_dir = _setup_base(tmp_path)
    closeout_path = job_dir / "closeout" / "closeout.json"
    payload = json.loads(closeout_path.read_text(encoding="utf-8"))
    payload["result"] = "FAIL"
    closeout_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    advance_task_status(job_dir, base_dir=base)
    assert _load_status(base) == "DOING"


def test_advance_task_status_missing_task(tmp_path: Path) -> None:
    base = tmp_path
    roadmap = {
        "schema_version": "roadmap_v1",
        "modules": [{"module_id": "core", "name": "Core"}],
        "tasks": [],
    }
    _write(base / "docs" / "mswea" / "roadmap" / "roadmap_v1.json", roadmap)

    job_dir = base / "artifacts" / "mswea" / "tasks" / "job-2"
    closeout = {
        "schema_version": "closeout_v1",
        "job_id": "job-2",
        "task_id": "MISSING",
        "result": "PASS",
    }
    _write(job_dir / "closeout" / "closeout.json", closeout)

    with pytest.raises(ValueError, match="task_id not in roadmap"):
        advance_task_status(job_dir, base_dir=base)
