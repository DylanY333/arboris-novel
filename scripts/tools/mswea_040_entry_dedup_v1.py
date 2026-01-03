#!/usr/bin/env python3
"""MSWEA-040 entry de-dup v1 (canonical index writer)."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Tuple


def _load_index(path: Path) -> Dict[str, dict]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            return data
    except Exception:
        return {}
    return {}


def _save_index(path: Path, data: Dict[str, dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def enforce_entry_dedup(
    index_path: Path,
    canonical_key: str,
    task_type: str,
    source: str,
    task_id: str,
) -> bool:
    """Return True if accepted; False if duplicate."""
    index = _load_index(index_path)

    if canonical_key in index:
        return False

    index[canonical_key] = {
        "first_task_id": task_id,
        "first_seen_at": datetime.now(timezone.utc).isoformat(),
        "source": source,
        "task_type": task_type,
    }
    _save_index(index_path, index)
    return True
