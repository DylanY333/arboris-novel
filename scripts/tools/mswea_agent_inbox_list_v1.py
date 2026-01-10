#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, Optional, List


def _resolve_artifacts_root(factory_root: Optional[str], artifacts_root: Optional[str]) -> Path:
    if artifacts_root:
        return Path(artifacts_root).expanduser().resolve()
    if factory_root:
        return Path(factory_root).expanduser().resolve() / "artifacts"
    raise ValueError("factory_root or artifacts_root is required")


def _load_entries(inbox_dir: Path) -> List[dict]:
    entries: List[dict] = []
    if not inbox_dir.exists():
        return entries
    for path in sorted(inbox_dir.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        entries.append(payload)
    entries.sort(key=lambda item: item.get("entry_id", ""))
    return entries


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA agent inbox list v1")
    parser.add_argument("--factory-root")
    parser.add_argument("--artifacts-root")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    artifacts_root = _resolve_artifacts_root(args.factory_root, args.artifacts_root)
    inbox_dir = artifacts_root / "agent_inbox_v1" / "entries"
    entries = _load_entries(inbox_dir)

    print(f"INBOX_JOBS_FOUND={len(entries)}")
    for entry in entries:
        entry_id = entry.get("entry_id", "")
        task_id = entry.get("task_id", "")
        source = entry.get("source", "")
        print(f"- {entry_id} task_id={task_id} source={source}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
