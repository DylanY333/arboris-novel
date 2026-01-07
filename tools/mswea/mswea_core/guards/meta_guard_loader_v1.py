#!/usr/bin/env python3
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[4]


def _load_manifest(path: Path) -> List[Dict[str, Any]]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_runlist(
    mode: str = "all",
    module: Optional[str] = None,
    manifest_path: Optional[Path] = None,
    repo_root: Optional[Path] = None,
) -> Dict[str, List[str]]:
    root = repo_root or _repo_root()
    manifest = manifest_path or root / "docs" / "mswea" / "contracts" / "guard_manifest_v1.json"
    entries = _load_manifest(manifest)

    sorted_entries = sorted(entries, key=lambda item: item.get("guard_id", ""))
    runlist: List[str] = []
    missing: List[str] = []

    for entry in sorted_entries:
        guard_mode = entry.get("mode")
        if mode != "all" and guard_mode != mode:
            continue
        if module and entry.get("module") != module:
            continue
        guard_path = entry.get("guard_path", "")
        if not isinstance(guard_path, str):
            continue
        runlist.append(guard_path)
        guard_file = root / guard_path
        if not guard_file.is_file() or not guard_file.stat().st_mode & 0o111:
            missing.append(guard_path)

    return {"runlist": runlist, "missing": missing}


if __name__ == "__main__":
    result = load_runlist()
    print(json.dumps(result, indent=2, sort_keys=True))
