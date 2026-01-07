#!/usr/bin/env python3
import json
import sys
from pathlib import Path

REQUIRED_KEYS = [
    "guard_id",
    "guard_path",
    "task_ids",
    "module",
    "mode",
    "required_env",
    "expected_artifacts",
]
VALID_MODES = {"blocking", "observe"}


def _load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _schema_mentions_keys(schema_path: Path):
    text = schema_path.read_text(encoding="utf-8")
    missing = [key for key in REQUIRED_KEYS if key not in text]
    return missing


def validate_manifest(manifest_path: Path, schema_path: Path):
    errors = []

    if not manifest_path.is_file():
        errors.append(f"manifest_missing={manifest_path}")
        return errors
    if not schema_path.is_file():
        errors.append(f"schema_missing={schema_path}")
        return errors

    missing_keys = _schema_mentions_keys(schema_path)
    if missing_keys:
        errors.append(f"schema_missing_keys={','.join(missing_keys)}")

    manifest = _load_json(manifest_path)
    if not isinstance(manifest, list):
        errors.append("manifest_not_list")
        return errors

    seen_guard_ids = set()
    for idx, entry in enumerate(manifest):
        if not isinstance(entry, dict):
            errors.append(f"entry_{idx}_not_object")
            continue
        for key in REQUIRED_KEYS:
            if key not in entry:
                errors.append(f"entry_{idx}_missing_{key}")
        guard_id = entry.get("guard_id")
        if guard_id in seen_guard_ids:
            errors.append(f"guard_id_duplicate={guard_id}")
        if guard_id:
            seen_guard_ids.add(guard_id)
        task_ids = entry.get("task_ids")
        if isinstance(task_ids, list):
            if task_ids != sorted(task_ids):
                errors.append(f"task_ids_unsorted={guard_id}")
        else:
            errors.append(f"task_ids_invalid={guard_id}")
        mode = entry.get("mode")
        if mode not in VALID_MODES:
            errors.append(f"mode_invalid={guard_id}")
        guard_path = entry.get("guard_path", "")
        if not isinstance(guard_path, str) or not guard_path.startswith("scripts/guards/"):
            errors.append(f"guard_path_invalid={guard_id}")
        if not guard_path.endswith(".sh"):
            errors.append(f"guard_path_ext_invalid={guard_id}")

    return errors


def main():
    repo_root = Path(__file__).resolve().parents[2]
    manifest_path = repo_root / "docs" / "mswea" / "contracts" / "guard_manifest_v1.json"
    schema_path = repo_root / "docs" / "mswea" / "contracts" / "guard_manifest_schema_v1.md"

    errors = validate_manifest(manifest_path, schema_path)
    if errors:
        print("GUARD_MANIFEST_VALIDATE=FAIL")
        for error in errors:
            print(f"ERROR={error}")
        return 1

    print("GUARD_MANIFEST_VALIDATE=PASS")
    print(f"entries={len(_load_json(manifest_path))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
