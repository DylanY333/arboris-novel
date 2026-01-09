from pathlib import Path

from tools.mswea.mswea_core.roadmap.snapshot_builder_v1 import build_snapshot


def _write(path: Path, payload: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(payload, encoding="utf-8")


def test_build_snapshot_deterministic(tmp_path: Path) -> None:
    roadmap = """
    {
      "schema_version": "roadmap_v1",
      "modules": [
        {"module_id": "alpha", "name": "Alpha"},
        {"module_id": "beta", "name": "Beta"}
      ],
      "tasks": [
        {"task_id": "T-1", "module_id": "alpha", "title": "Task 1"},
        {"task_id": "T-2", "module_id": "alpha", "title": "Task 2", "depends_on": ["T-1"]},
        {"task_id": "T-3", "module_id": "beta", "title": "Task 3", "depends_on": ["T-2"]}
      ]
    }
    """
    ledger = "\n".join(
        [
            '{"task_id": "T-1", "event_type": "RUN_STARTED", "result": "PASS"}',
            '{"task_id": "T-2", "event_type": "CLOSEOUT_WRITTEN", "result": "PASS"}',
            '{"task_id": "T-3", "event_type": "BLOCKED", "result": "BLOCKED"}',
        ]
    )

    _write(tmp_path / "docs" / "mswea" / "roadmap" / "roadmap_v1.json", roadmap)
    _write(tmp_path / "artifacts" / "mswea" / "roadmap" / "ledger_v1.jsonl", ledger)

    first = build_snapshot(base_dir=tmp_path, generated_at="2025-01-01T00:00:00Z")
    second = build_snapshot(base_dir=tmp_path, generated_at="2025-01-01T00:00:00Z")

    snapshot_json = tmp_path / "artifacts" / "mswea" / "roadmap" / "snapshot_v1.json"
    snapshot_md = tmp_path / "artifacts" / "mswea" / "roadmap" / "snapshot_v1.md"

    assert snapshot_json.exists()
    assert snapshot_md.exists()
    assert first == second

    statuses = {task["task_id"]: task["status"] for task in first["tasks"]}
    assert statuses["T-1"] == "DOING"
    assert statuses["T-2"] == "DONE"
    assert statuses["T-3"] == "BLOCKED"

    assert "ready_tasks" in first
    assert "locked_tasks_count" in first
    assert "T-1" in first["ready_tasks"]
    assert first["locked_tasks_count"] == 1
