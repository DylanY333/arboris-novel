import json
from pathlib import Path

from tools.mswea.mswea_core.roadmap.taskcard_register_v1 import register_taskcard


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_register_taskcard_updates_roadmap(tmp_path: Path) -> None:
    base = tmp_path
    roadmap = {
        "schema_version": "roadmap_v1",
        "modules": [{"module_id": "core", "name": "Core"}],
        "tasks": [],
    }
    _write(base / "docs" / "mswea" / "roadmap" / "roadmap_v1.json", roadmap)

    taskcard_path = base / "docs" / "mswea" / "taskcards" / "MSWEA-TEST-001.md"
    taskcard_path.parent.mkdir(parents=True, exist_ok=True)
    taskcard_path.write_text(
        "# MSWEA-TEST-001\nTitle: Test Task\nEvidence: echo ok\n",
        encoding="utf-8",
    )

    added = register_taskcard(taskcard_path, base_dir=base)
    assert added is True

    updated = json.loads(
        (base / "docs" / "mswea" / "roadmap" / "roadmap_v1.json").read_text(encoding="utf-8")
    )
    tasks = updated["tasks"]
    assert tasks[0]["task_id"] == "MSWEA-TEST-001"
    assert tasks[0]["status"] == "PLANNED"

    ledger = base / "artifacts" / "mswea" / "roadmap" / "ledger_v1.jsonl"
    snapshot = base / "artifacts" / "mswea" / "roadmap" / "snapshot_v1.json"

    assert ledger.exists()
    assert snapshot.exists()
    ledger_lines = ledger.read_text(encoding="utf-8").splitlines()
    assert any("TASK_REGISTERED" in line for line in ledger_lines)
