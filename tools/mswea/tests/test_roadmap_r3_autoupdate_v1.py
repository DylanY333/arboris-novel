import json
from pathlib import Path

import pytest

from tools.mswea.mswea_core.closeout.generator_v1 import generate_closeout


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_closeout_triggers_roadmap_update(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)

    job_dir = tmp_path / "artifacts" / "mswea" / "tasks" / "job-1"
    policy_dir = job_dir / "policy_pack"
    policy_dir.mkdir(parents=True, exist_ok=True)

    pack_index = {
        "job_id": "job-1",
        "task_id": "TASK-1",
        "state": "PASS",
        "blockers": [],
        "assumptions_triggered": [],
    }
    _write(policy_dir / "pack_index.json", pack_index)
    (policy_dir / "pack.md").write_text("# Pack\n\n## Next steps\n- ok\n", encoding="utf-8")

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
    _write(tmp_path / "docs" / "mswea" / "roadmap" / "roadmap_v1.json", roadmap)

    generate_closeout(str(job_dir))

    ledger = tmp_path / "artifacts" / "mswea" / "roadmap" / "ledger_v1.jsonl"
    snapshot = tmp_path / "artifacts" / "mswea" / "roadmap" / "snapshot_v1.json"
    closeout_md = job_dir / "closeout" / "closeout.md"

    assert ledger.exists()
    assert snapshot.exists()
    assert closeout_md.exists()

    assert "ROADMAP_UPDATE=PASS" in closeout_md.read_text(encoding="utf-8")

    docs_files = list((tmp_path / "docs").rglob("*") if (tmp_path / "docs").exists() else [])
    docs_files = [path for path in docs_files if path.is_file()]
    assert docs_files == [tmp_path / "docs" / "mswea" / "roadmap" / "roadmap_v1.json"]
