import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_trend_miner_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_trend_miner_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_trend_miner(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    snapshot = factory_root / "roadmap_snapshot_v1.json"
    snapshot.write_text(
        json.dumps(
            {
                "tasks": [
                    {
                        "task_id": "FACTORY-021",
                        "status": "BLOCKED",
                        "blocked_reason": "Approval Packet",
                        "blocked_since": "2024-01-01T00:00:00+00:00",
                    }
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
                {"task_id": "X", "event": "FAIL", "reason": "mswea_git_write_impl_001"},
                {"task_id": "Y", "guard": "mswea_git_write_impl_001"},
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
            "--now-iso",
            "2024-02-01T00:00:00+00:00",
            "--blocked-days",
            "7",
        ]
    )
    assert rc == 0

    md_path = factory_root / "dashboards" / "factory_trends_v1.md"
    content = md_path.read_text(encoding="utf-8")
    assert "## Top 3 Governance Improvements" in content
