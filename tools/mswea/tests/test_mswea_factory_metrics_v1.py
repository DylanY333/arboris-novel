import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_metrics_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_metrics_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_factory_metrics(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    snapshot = factory_root / "roadmap_snapshot_v1.json"
    snapshot.write_text(
        json.dumps(
            {
                "tasks": [
                    {"task_id": "A", "status": "READY"},
                    {"task_id": "B", "status": "BLOCKED"},
                    {"task_id": "C", "status": "FAILED"},
                    {"task_id": "D", "status": "DONE"},
                ]
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    ledger = factory_root / "task_ledger_v1.json"
    ledger.write_text(
        json.dumps(
            [
                {
                    "task_id": "A",
                    "event": "ENQUEUED",
                    "timestamp": "2024-01-01T00:00:00+00:00",
                },
                {
                    "task_id": "A",
                    "event": "APPLIED",
                    "timestamp": "2024-01-01T01:00:00+00:00",
                },
                {
                    "task_id": "C",
                    "event": "FAIL",
                    "timestamp": "2024-01-01T00:00:00+00:00",
                },
                {
                    "task_id": "C",
                    "event": "FIXED",
                    "timestamp": "2024-01-01T02:00:00+00:00",
                },
            ],
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    rc = module.main(
        [
            "--factory-root",
            str(factory_root),
            "--snapshot-path",
            str(snapshot),
            "--ledger-path",
            str(ledger),
        ]
    )
    assert rc == 0

    metrics_path = factory_root / "dashboards" / "factory_metrics_weekly_v1.json"
    payload = json.loads(metrics_path.read_text(encoding="utf-8"))
    assert payload["total_tasks"] == 4
    assert payload["ready_tasks"] == 1
    assert payload["blocked_tasks"] == 1
    assert payload["failed_tasks"] == 1
