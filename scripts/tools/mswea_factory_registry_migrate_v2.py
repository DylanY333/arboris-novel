#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, Optional


def _load_registry(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _migrate_registry(data: dict) -> dict:
    projects = []
    for entry in data.get("projects", []):
        if not isinstance(entry, dict):
            continue
        if "stations" in entry and isinstance(entry.get("stations"), list):
            projects.append(entry)
            continue
        station = {
            "station_id": "default",
            "git_station_root": entry.get("git_station_root", ""),
            "remote": entry.get("remote", ""),
            "default_branch": entry.get("default_branch", ""),
            "status": entry.get("status", ""),
        }
        updated = dict(entry)
        updated["stations"] = [station]
        projects.append(updated)
    return {"factory_root": data.get("factory_root"), "projects": projects}


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory registry migrate v2")
    parser.add_argument("--factory-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    registry_path = factory_root / "registry.json"
    backup_path = registry_path.with_suffix(".json.bak")
    data = _load_registry(registry_path)
    migrated = _migrate_registry(data)
    _write_json(backup_path, data)
    _write_json(registry_path, migrated)
    print(f"REGISTRY_PATH={registry_path}")
    print(f"BACKUP_PATH={backup_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
