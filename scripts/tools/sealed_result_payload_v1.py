#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Iterable, Optional


def _utc_now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def _fsync_dir(path: Path) -> None:
    try:
        fd = os.open(path, os.O_RDONLY)
    except OSError:
        return
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _atomic_write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(f".tmp.{path.name}")
    data = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    with open(tmp_path, "w", encoding="utf-8") as handle:
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(tmp_path, path)
    _fsync_dir(path.parent)


def _canonical_json(payload: dict) -> str:
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _hash_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]


def _run_git(args: list[str]) -> str:
    result = subprocess.run(
        ["git", *args],
        check=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    return result.stdout.strip()


def _diff_summary() -> str:
    try:
        diff_text = _run_git(["show", "--stat", "--format=%H", "-n", "1"])
    except subprocess.CalledProcessError:
        diff_text = ""
    if diff_text:
        return f"hash:{_hash_text(diff_text)}"
    return "hash:unknown"


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build sealed result payload v1.")
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--guard-result", required=True, choices=["PASS", "FAIL"])
    parser.add_argument("--stdout-path", required=True)
    parser.add_argument("--payload-path", required=True)
    parser.add_argument("--commit-sha")
    parser.add_argument("--diff-summary")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)

    system_role = os.environ.get("SYSTEM_ROLE")
    if system_role and system_role != "MAC_A_FACTORY":
        print("ERROR=SYSTEM_ROLE_MISMATCH expected MAC_A_FACTORY", file=sys.stderr)
        return 2

    stdout_path = Path(args.stdout_path).expanduser()
    if not stdout_path.exists():
        print(f"ERROR=STDOUT_PATH_MISSING path={stdout_path}", file=sys.stderr)
        return 2

    commit_sha = args.commit_sha
    if not commit_sha:
        try:
            commit_sha = _run_git(["rev-parse", "HEAD"])
        except subprocess.CalledProcessError as exc:
            print(f"ERROR=GIT_COMMIT_SHA_FAILED {exc}", file=sys.stderr)
            return 2

    diff_summary = args.diff_summary or _diff_summary()

    payload = {
        "task_id": args.task_id,
        "commit_sha": commit_sha,
        "guard_result": args.guard_result,
        "evidence": {
            "stdout_path": str(stdout_path),
            "diff_summary": diff_summary,
            "timestamp_utc": _utc_now_iso(),
        },
    }

    payload_path = Path(args.payload_path).expanduser()
    _atomic_write_json(payload_path, payload)

    payload_hash = _hash_text(_canonical_json(payload))
    print(f"SEALED_PAYLOAD_PATH={payload_path}")
    print(f"SEALED_PAYLOAD_SHA256={payload_hash}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
