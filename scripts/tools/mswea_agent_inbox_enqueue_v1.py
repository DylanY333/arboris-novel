#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
import time
from pathlib import Path
from typing import Iterable, Optional


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _resolve_artifacts_root(factory_root: Optional[str], artifacts_root: Optional[str]) -> Path:
    if artifacts_root:
        return Path(artifacts_root).expanduser().resolve()
    if factory_root:
        return Path(factory_root).expanduser().resolve() / "artifacts"
    raise ValueError("factory_root or artifacts_root is required")


def _load_payload(payload_path: Optional[str], payload_text: Optional[str]) -> bytes:
    if payload_path:
        return Path(payload_path).expanduser().read_bytes()
    if payload_text is not None:
        return payload_text.encode("utf-8")
    raise ValueError("payload_path or payload_text is required")


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA agent inbox enqueue v1")
    parser.add_argument("--factory-root")
    parser.add_argument("--artifacts-root")
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--payload-path")
    parser.add_argument("--payload-text")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    artifacts_root = _resolve_artifacts_root(args.factory_root, args.artifacts_root)
    payload_bytes = _load_payload(args.payload_path, args.payload_text)
    payload_hash = hashlib.sha256(payload_bytes).hexdigest()
    entry_id = f"{args.task_id}-{payload_hash[:12]}"

    inbox_dir = artifacts_root / "agent_inbox_v1" / "entries"
    inbox_dir.mkdir(parents=True, exist_ok=True)

    payload_file = inbox_dir / f"{entry_id}.payload"
    meta_file = inbox_dir / f"{entry_id}.json"

    payload_file.write_bytes(payload_bytes)
    meta = {
        "entry_id": entry_id,
        "task_id": args.task_id,
        "source": args.source,
        "payload_hash": payload_hash,
        "created_at": _now_iso(),
        "payload_file": payload_file.name,
    }
    meta_file.write_text(json.dumps(meta, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print("INBOX_VERSION=v1")
    print(f"ENQUEUED_ID={entry_id}")
    print(f"TASK_ID={args.task_id}")
    print(f"PAYLOAD_HASH={payload_hash}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
