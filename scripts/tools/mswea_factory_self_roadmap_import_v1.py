#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, List, Optional, Set


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _collect_guard_paths(repo_root: Path) -> List[str]:
    guards_dir = repo_root / "scripts" / "guards"
    if not guards_dir.exists():
        return []
    paths = sorted(guards_dir.glob("*.sh"))
    return [f"./scripts/guards/{path.name}" for path in paths]


def _collect_tags(repo_root: Path) -> List[str]:
    tags: Set[str] = set()
    tags_dir = repo_root / ".git" / "refs" / "tags"
    if tags_dir.exists():
        for path in tags_dir.rglob("*"):
            if path.is_file():
                tags.add(path.relative_to(tags_dir).as_posix())
    packed_refs = repo_root / ".git" / "packed-refs"
    if packed_refs.exists():
        for line in packed_refs.read_text(encoding="utf-8").splitlines():
            if not line or line.startswith("#") or line.startswith("^"):
                continue
            parts = line.split()
            if len(parts) == 2 and parts[1].startswith("refs/tags/"):
                tags.add(parts[1].replace("refs/tags/", ""))
    return sorted(tags)


def _collect_task_ids(guards: List[str]) -> List[str]:
    task_ids = []
    for guard in guards:
        name = Path(guard).name
        if name.startswith("mswea_"):
            task_ids.append(name.replace("_v1_run_all.sh", "").upper())
    return sorted(set(task_ids))


def _ensure_registry(path: Path, factory_root: Path) -> dict:
    if path.exists():
        return _load_json(path)
    return {"factory_root": str(factory_root), "projects": []}


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory self roadmap import v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--repo-root", default=str(Path.cwd()))
    parser.add_argument("--apply", action="store_true")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    repo_root = Path(args.repo_root).expanduser().resolve()
    dry_run = not args.apply

    guards = _collect_guard_paths(repo_root)
    tags = _collect_tags(repo_root)
    task_ids = _collect_task_ids(guards)

    registry_path = factory_root / "registry.json"
    registry = _ensure_registry(registry_path, factory_root)
    projects = registry.get("projects", [])

    project_entry = {
        "project_id": "factory-self",
        "repo_root": str(repo_root),
        "git_station_root": "",
        "artifacts_root": str(factory_root / "artifacts" / "factory-self"),
        "remote": "",
        "default_branch": "task/next",
        "status": "active",
        "type": "SYSTEM",
        "metadata": {
            "tags": tags,
            "guards": guards,
            "task_ids": task_ids,
        },
    }

    print(f"DRY_RUN={1 if dry_run else 0}")
    print(f"TAGS_COUNT={len(tags)}")
    print(f"GUARDS_COUNT={len(guards)}")
    print(f"TASK_IDS_COUNT={len(task_ids)}")

    if dry_run:
        return 0

    projects = [entry for entry in projects if entry.get("project_id") != "factory-self"]
    projects.append(project_entry)
    registry["projects"] = projects
    _write_json(registry_path, registry)
    print("IMPORT_RESULT=APPLIED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
