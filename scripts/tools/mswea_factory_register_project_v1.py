#!/usr/bin/env python3
import argparse
import json
from pathlib import Path
from typing import Iterable, Optional


REQUIRED_FIELDS = (
    "project_id",
    "repo_root",
    "git_station_root",
    "artifacts_root",
    "remote",
    "default_branch",
    "status",
)
PATH_FIELDS = ("repo_root", "git_station_root", "artifacts_root")


def _fail(message: str) -> int:
    print(f"ERROR: {message}")
    return 1


def _ensure_absolute(value: str, label: str) -> Path:
    path = Path(value).expanduser()
    if not path.is_absolute():
        raise ValueError(f"{label} must be absolute: {value}")
    return path.resolve()


def _validate_registry(data: dict) -> None:
    if not isinstance(data, dict):
        raise ValueError("registry must be a JSON object")
    if "factory_root" not in data or "projects" not in data:
        raise ValueError("registry must include factory_root and projects")
    if not isinstance(data["projects"], list):
        raise ValueError("projects must be a list")
    for entry in data["projects"]:
        if not isinstance(entry, dict):
            raise ValueError("each project entry must be an object")
        missing = [key for key in REQUIRED_FIELDS if key not in entry]
        if missing:
            raise ValueError(f"project entry missing fields: {', '.join(missing)}")
        for key in PATH_FIELDS:
            if not Path(str(entry.get(key, ""))).is_absolute():
                raise ValueError(f"{key} must be absolute: {entry.get(key)}")
        if entry.get("status") not in ("active", "paused"):
            raise ValueError("status must be active|paused")


def _load_registry(path: Path) -> dict:
    if not path.exists():
        raise ValueError(f"registry not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    _validate_registry(data)
    return data


def _update_project(entries: list, project: dict) -> None:
    for idx, entry in enumerate(entries):
        if entry.get("project_id") == project["project_id"]:
            entries[idx] = project
            return
    entries.append(project)


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory register project v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--repo-root", required=True)
    parser.add_argument("--git-station-root", required=True)
    parser.add_argument("--artifacts-root", required=True)
    parser.add_argument("--remote", required=True)
    parser.add_argument("--default-branch", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    try:
        factory_root = _ensure_absolute(args.factory_root, "factory_root")
        repo_root = _ensure_absolute(args.repo_root, "repo_root")
        git_station_root = _ensure_absolute(args.git_station_root, "git_station_root")
        artifacts_root = _ensure_absolute(args.artifacts_root, "artifacts_root")
    except ValueError as exc:
        return _fail(str(exc))

    registry_path = factory_root / "registry.json"
    try:
        data = _load_registry(registry_path)
    except ValueError as exc:
        return _fail(str(exc))

    project = {
        "project_id": args.project_id,
        "repo_root": str(repo_root),
        "git_station_root": str(git_station_root),
        "artifacts_root": str(artifacts_root),
        "remote": args.remote,
        "default_branch": args.default_branch,
        "status": "active",
    }

    entries = data["projects"]
    _update_project(entries, project)

    registry_path.write_text(
        json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
