#!/usr/bin/env python3
"""MSWEA-040 entry de-dup probe (stub).

This probe simulates entry-level de-dup behavior against a local index.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


def sha256_hex(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def canonical_key() -> str:
    normalized_task_type = "mswea_entry"
    normalized_source = "inbox/example"
    payload = "example_payload_v1"
    normalized_payload_hash = sha256_hex(payload)
    raw = f"{normalized_task_type}|{normalized_source}|{normalized_payload_hash}"
    return sha256_hex(raw)


def load_index(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save_index(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work-dir", required=True)
    args = ap.parse_args()

    work_dir = Path(args.work_dir)
    index_path = work_dir / "canonical_index" / "index.json"

    key = canonical_key()
    index = load_index(index_path)

    if key in index:
        print(f"REJECT_DUP canonical_key={key}")
    else:
        index[key] = {
            "first_task_id": "mswea-040-stub",
            "first_seen_at": datetime.now(timezone.utc).isoformat(),
            "source": "inbox/example",
            "task_type": "mswea_entry",
        }
        save_index(index_path, index)
        print(f"ACCEPT canonical_key={key} task_id=mswea-040-stub")

    index = load_index(index_path)
    print(f"INDEX_ENTRY_COUNT canonical_key={key} count={len(index)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
