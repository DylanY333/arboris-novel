import json
from pathlib import Path

from tools.mswea.mswea_core.guards.meta_guard_loader_v1 import load_runlist


def _write_manifest(path: Path, entries) -> None:
    path.write_text(json.dumps(entries, indent=2) + "\n", encoding="utf-8")


def _make_guard(root: Path, rel_path: str, executable: bool = True) -> None:
    guard_path = root / rel_path
    guard_path.parent.mkdir(parents=True, exist_ok=True)
    guard_path.write_text("#!/usr/bin/env bash\n", encoding="utf-8")
    if executable:
        guard_path.chmod(guard_path.stat().st_mode | 0o111)


def test_meta_guard_loader_order_and_missing(tmp_path):
    repo_root = tmp_path
    manifest_path = repo_root / "docs" / "mswea" / "contracts" / "guard_manifest_v1.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    entries = [
        {
            "guard_id": "guard-b",
            "guard_path": "scripts/guards/guard_b.sh",
            "task_ids": ["TASK-2"],
            "module": "core",
            "mode": "blocking",
        },
        {
            "guard_id": "guard-a",
            "guard_path": "scripts/guards/guard_a.sh",
            "task_ids": ["TASK-1"],
            "module": "core",
            "mode": "observe",
        },
    ]
    _write_manifest(manifest_path, entries)
    _make_guard(repo_root, "scripts/guards/guard_a.sh", executable=True)

    result = load_runlist(manifest_path=manifest_path, repo_root=repo_root)

    assert result["runlist"] == [
        "scripts/guards/guard_a.sh",
        "scripts/guards/guard_b.sh",
    ]
    assert result["missing"] == ["scripts/guards/guard_b.sh"]


def test_meta_guard_loader_mode_filter(tmp_path):
    repo_root = tmp_path
    manifest_path = repo_root / "docs" / "mswea" / "contracts" / "guard_manifest_v1.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    entries = [
        {
            "guard_id": "guard-b",
            "guard_path": "scripts/guards/guard_b.sh",
            "task_ids": ["TASK-2"],
            "module": "core",
            "mode": "blocking",
        },
        {
            "guard_id": "guard-a",
            "guard_path": "scripts/guards/guard_a.sh",
            "task_ids": ["TASK-1"],
            "module": "core",
            "mode": "observe",
        },
    ]
    _write_manifest(manifest_path, entries)
    _make_guard(repo_root, "scripts/guards/guard_a.sh", executable=True)
    _make_guard(repo_root, "scripts/guards/guard_b.sh", executable=True)

    blocking = load_runlist(mode="blocking", manifest_path=manifest_path, repo_root=repo_root)
    observe = load_runlist(mode="observe", manifest_path=manifest_path, repo_root=repo_root)

    assert blocking["runlist"] == ["scripts/guards/guard_b.sh"]
    assert observe["runlist"] == ["scripts/guards/guard_a.sh"]
