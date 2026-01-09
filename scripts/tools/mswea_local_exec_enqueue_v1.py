#!/usr/bin/env python3
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
from typing import Optional


def _hash_patch(path: Path) -> str:
    data = path.read_bytes()
    return hashlib.sha256(data).hexdigest()[:16]


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def enqueue_patch(
    patch_path: Path,
    artifacts_root: Path,
    task_id: str,
    commit_message: str,
    merge_chain: bool,
    tag_name: Optional[str],
) -> str:
    inbox_dir = artifacts_root / "mswea" / "local_exec" / "inbox"
    inbox_dir.mkdir(parents=True, exist_ok=True)

    job_id = _hash_patch(patch_path)
    patch_dest = inbox_dir / f"{job_id}.patch"
    manifest_dest = inbox_dir / f"{job_id}.json"

    if not patch_dest.exists():
        patch_dest.write_bytes(patch_path.read_bytes())

    manifest = {
        "id": job_id,
        "task_id": task_id,
        "patch_path": patch_dest.name,
        "target_branch": "task/next",
        "merge_chain": merge_chain,
        "tag_name": tag_name,
        "commit_message": commit_message,
    }
    _write_json(manifest_dest, manifest)
    return job_id


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA local exec enqueue v1")
    parser.add_argument("--patch", required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--commit-message", required=True)
    parser.add_argument("--merge-chain", action="store_true")
    parser.add_argument("--tag-name", default=None)
    parser.add_argument("--artifacts-root", default="artifacts")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    job_id = enqueue_patch(
        Path(args.patch),
        Path(args.artifacts_root),
        args.task_id,
        args.commit_message,
        args.merge_chain,
        args.tag_name,
    )
    print(f"ENQUEUED_ID={job_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
