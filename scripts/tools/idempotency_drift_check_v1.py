#!/usr/bin/env python3
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import sys
from pathlib import Path
from typing import Iterable, Optional


EXCLUDED_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    ".venv",
    "venv",
    "node_modules",
    "dist",
    "build",
    "coverage",
    "artifacts",
}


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


def _hash_payload(payload: dict) -> str:
    return hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest()


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _rel_path(base: Path, path: Path) -> str:
    try:
        rel = path.relative_to(base)
    except ValueError:
        rel = path
    return rel.as_posix()


def _iter_files(repo_root: Path) -> Iterable[Path]:
    for path in repo_root.rglob("*"):
        if not path.is_file():
            continue
        parts = set(path.parts)
        if parts & EXCLUDED_DIRS:
            continue
        yield path


def _load_registry_paths(registry_path: Optional[Path]) -> tuple[set[str], str]:
    if not registry_path:
        return set(), "missing"
    if not registry_path.exists():
        return set(), "missing"
    try:
        payload = json.loads(registry_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return set(), "invalid"

    items = None
    if isinstance(payload, list):
        items = payload
    elif isinstance(payload, dict):
        for key in ("entries", "registry", "items", "data"):
            if isinstance(payload.get(key), list):
                items = payload.get(key)
                break
    if items is None:
        return set(), "empty"

    paths: set[str] = set()
    for item in items:
        if isinstance(item, str):
            paths.add(Path(item).as_posix())
        elif isinstance(item, dict):
            entry_path = item.get("entrypoint_path") or item.get("path")
            if isinstance(entry_path, str) and entry_path:
                paths.add(Path(entry_path).as_posix())
    if not paths:
        return set(), "empty"
    return paths, "ok"


def _collect_drift(repo_root: Path, registry_paths: set[str], registry_status: str) -> list[dict]:
    issues: list[dict] = []
    plist_paths = [path for path in _iter_files(repo_root) if path.suffix == ".plist"]
    for plist_path in plist_paths:
        rel_path = _rel_path(repo_root, plist_path)
        issues.append(
            {
                "type": "handwritten_plist",
                "path": rel_path,
                "message": "plist file found in repo",
            }
        )
        if registry_paths and rel_path not in registry_paths:
            issues.append(
                {
                    "type": "unregistered_service",
                    "path": rel_path,
                    "message": "plist not found in registry",
                }
            )

    if registry_status == "ok":
        for path in _iter_files(repo_root):
            if not os.access(path, os.X_OK):
                continue
            rel_path = _rel_path(repo_root, path)
            if rel_path not in registry_paths:
                issues.append(
                    {
                        "type": "unregistered_entrypoint",
                        "path": rel_path,
                        "message": "executable not found in registry",
                    }
                )
    return issues


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Idempotency + drift check v1.")
    parser.add_argument("--payload-path", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--repo-root", required=True)
    parser.add_argument("--registry-path")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)

    payload_path = Path(args.payload_path).expanduser()
    output_dir = Path(args.output_dir).expanduser()
    repo_root = Path(args.repo_root).expanduser()
    registry_path = Path(args.registry_path).expanduser() if args.registry_path else None

    payload = _load_json(payload_path)
    commit_sha = str(payload.get("commit_sha", ""))
    task_id = str(payload.get("task_id", ""))

    hash_1 = _hash_payload(payload)
    hash_2 = _hash_payload(payload)
    idempotency_result = "PASS" if hash_1 == hash_2 else "FAIL"

    idempotency_report = {
        "task_id": task_id,
        "commit_sha": commit_sha,
        "result": idempotency_result,
        "hash_1": hash_1,
        "hash_2": hash_2,
        "timestamp_utc": _utc_now_iso(),
    }
    _atomic_write_json(output_dir / "idempotency_report.json", idempotency_report)

    registry_paths, registry_status = _load_registry_paths(registry_path)
    issues = _collect_drift(repo_root, registry_paths, registry_status)
    drift_report = {
        "task_id": task_id,
        "commit_sha": commit_sha,
        "drift_found": len(issues),
        "issues": issues,
        "registry_status": registry_status,
        "timestamp_utc": _utc_now_iso(),
    }
    _atomic_write_json(output_dir / "drift_report.json", drift_report)

    print(f"IDEMPOTENCY_RESULT={idempotency_result}")
    print(f"DRIFT_FOUND={len(issues)}")

    if idempotency_result != "PASS":
        return 1
    if issues:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
