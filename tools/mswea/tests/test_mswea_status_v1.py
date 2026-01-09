import json
import os
import subprocess
from pathlib import Path


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_mswea_status_outputs_sections(tmp_path: Path) -> None:
    snapshot = {
        "schema_version": "snapshot_v1",
        "modules": [
            {"module_id": "core", "name": "Core", "progress": {"done": 1, "total": 2}}
        ],
        "tasks": [
            {"task_id": "T-1", "module_id": "core", "title": "Task 1", "status": "PLANNED"},
            {"task_id": "T-2", "module_id": "core", "title": "Task 2", "status": "BLOCKED"},
        ],
        "ready_tasks": ["T-1", "T-3"],
        "locked_tasks_count": 1,
    }
    ledger_lines = [
        {"task_id": "T-1", "event_type": "RUN_STARTED", "result": "PASS"},
        {"task_id": "T-2", "event_type": "BLOCKED", "result": "BLOCKED"},
    ]

    taskcard_path = tmp_path / "docs" / "mswea" / "taskcards" / "T-2.md"
    taskcard_path.parent.mkdir(parents=True, exist_ok=True)
    taskcard_path.write_text("# T-2\n", encoding="utf-8")

    _write(
        tmp_path / "artifacts" / "mswea" / "roadmap" / "snapshot_v1.json",
        snapshot,
    )
    _write(
        tmp_path / "docs" / "mswea" / "roadmap" / "roadmap_v1.json",
        {
            "schema_version": "roadmap_v1",
            "modules": [{"module_id": "core", "name": "Core"}],
            "tasks": [
                {"task_id": "T-1", "module_id": "core", "title": "Task 1"},
                {"task_id": "T-2", "module_id": "core", "title": "Task 2", "depends_on": ["T-1"]},
            ],
        },
    )
    ledger_path = tmp_path / "artifacts" / "mswea" / "roadmap" / "ledger_v1.jsonl"
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    ledger_path.write_text(
        "\n".join(json.dumps(line) for line in ledger_lines) + "\n",
        encoding="utf-8",
    )

    env = os.environ.copy()
    env["MSWEA_BASE_DIR"] = str(tmp_path)
    result = subprocess.run(
        ["python3", "scripts/tools/mswea_status_v1.py"],
        cwd=Path.cwd(),
        capture_output=True,
        text=True,
        env=env,
        check=True,
    )

    output = result.stdout
    assert "Modules" in output
    assert "Blocked" in output
    assert "Next READY Top 5" in output
    assert "LOCKED T-2 missing=[T-1]" in output
    assert "Ledger" in output
    assert "T-2" in output
    assert "TASKCARD=docs/mswea/taskcards/T-2.md" in output
