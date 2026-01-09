import json
from pathlib import Path

from tools.mswea.mswea_core.schedule.queue_builder_v1 import build_queue


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_queue_builder_deterministic(tmp_path: Path) -> None:
    artifacts_root = tmp_path / "artifacts"
    repo_root = tmp_path / "repo"
    (repo_root / "docs" / "mswea" / "roadmap").mkdir(parents=True, exist_ok=True)

    snapshot = {
        "schema_version": "snapshot_v1",
        "ready_tasks": ["B", "A"],
        "locked_tasks_count": 2,
    }
    roadmap = {
        "schema_version": "roadmap_v1",
        "modules": [
            {"module_id": "mswea", "name": "MSWEA"},
            {"module_id": "ns_ops", "name": "NS Ops"},
        ],
        "tasks": [
            {"task_id": "A", "module_id": "mswea", "title": "A"},
            {"task_id": "B", "module_id": "ns_ops", "title": "B"},
        ],
    }

    _write(artifacts_root / "mswea" / "roadmap" / "snapshot_v1.json", snapshot)
    _write(repo_root / "docs" / "mswea" / "roadmap" / "roadmap_v1.json", roadmap)

    first = build_queue(artifacts_root=artifacts_root, repo_root=repo_root)
    second = build_queue(artifacts_root=artifacts_root, repo_root=repo_root)

    assert first == second
    assert first["queues"]["mswea"] == ["A"]
    assert first["queues"]["ns_ops"] == ["B"]
    assert first["locked_count"] == 2
