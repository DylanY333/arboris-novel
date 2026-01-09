import json
from pathlib import Path

from tools.mswea.mswea_core.schedule.dispatch_plan_builder_v1 import build_dispatch_plan


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_dispatch_plan_builder_deterministic(tmp_path: Path) -> None:
    artifacts_root = tmp_path / "artifacts"
    queue = {
        "schema_version": "queue_v1",
        "queues": {
            "mswea": ["A", "B"],
            "ns_ops": ["C"],
        },
        "locked_count": 1,
    }
    _write(artifacts_root / "mswea" / "schedule" / "queue_v1.json", queue)

    context = {
        "A": {"priority": 1, "downstream_count": 2, "age_rank": 1},
        "B": {"priority": 0, "downstream_count": 1, "age_rank": 5},
        "C": {"priority": 2, "downstream_count": 0, "age_rank": 0},
    }

    first = build_dispatch_plan(artifacts_root, context, per_queue=1)
    second = build_dispatch_plan(artifacts_root, context, per_queue=1)

    assert first == second
    assert first["queues"]["mswea"]["selected"][0]["task_id"] == "A"
    assert first["queues"]["ns_ops"]["selected"][0]["task_id"] == "C"

    md_path = artifacts_root / "mswea" / "schedule" / "dispatch_plan_v1.md"
    assert md_path.exists()
