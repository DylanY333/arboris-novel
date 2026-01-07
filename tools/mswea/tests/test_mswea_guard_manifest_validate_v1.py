import json
from pathlib import Path

from scripts.tools.mswea_guard_manifest_validate_v1 import validate_manifest


def _write_json(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _write_schema(path: Path) -> None:
    content = """
# Guard Manifest Schema v1

- guard_id
- guard_path
- task_ids
- module
- mode
- required_env
- expected_artifacts
"""
    path.write_text(content.strip() + "\n", encoding="utf-8")


def test_guard_manifest_validate_pass(tmp_path):
    manifest = [
        {
            "guard_id": "guard-a",
            "guard_path": "scripts/guards/guard_a.sh",
            "task_ids": ["TASK-1"],
            "module": "core",
            "mode": "blocking",
            "required_env": [],
            "expected_artifacts": [],
        },
        {
            "guard_id": "guard-b",
            "guard_path": "scripts/guards/guard_b.sh",
            "task_ids": ["TASK-2", "TASK-3"],
            "module": "core",
            "mode": "observe",
            "required_env": [],
            "expected_artifacts": [],
        },
    ]
    manifest_path = tmp_path / "guard_manifest_v1.json"
    schema_path = tmp_path / "guard_manifest_schema_v1.md"
    _write_json(manifest_path, manifest)
    _write_schema(schema_path)

    errors = validate_manifest(manifest_path, schema_path)
    assert errors == []


def test_guard_manifest_validate_detects_errors(tmp_path):
    manifest = [
        {
            "guard_id": "guard-a",
            "guard_path": "guards/guard_a.sh",
            "task_ids": ["TASK-2", "TASK-1"],
            "module": "core",
            "mode": "invalid",
            "required_env": [],
            "expected_artifacts": [],
        },
        {
            "guard_id": "guard-a",
            "guard_path": "scripts/guards/guard_b.txt",
            "task_ids": "TASK-3",
            "module": "core",
            "mode": "blocking",
            "required_env": [],
            "expected_artifacts": [],
        },
    ]
    manifest_path = tmp_path / "guard_manifest_v1.json"
    schema_path = tmp_path / "guard_manifest_schema_v1.md"
    _write_json(manifest_path, manifest)
    _write_schema(schema_path)

    errors = validate_manifest(manifest_path, schema_path)
    assert any("guard_id_duplicate" in error for error in errors)
    assert any("task_ids_unsorted" in error for error in errors)
    assert any("mode_invalid" in error for error in errors)
    assert any("guard_path_invalid" in error for error in errors)
    assert any("guard_path_ext_invalid" in error for error in errors)
    assert any("task_ids_invalid" in error for error in errors)
