#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Iterable, Optional

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from scripts.tools.mswea_factory_seal_request_schema_v1 import validate_request


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _append_jsonl(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(payload, sort_keys=True) + "\n")


def _ensure_dirs(factory_root: Path) -> dict:
    base = factory_root / "decision_inbox"
    paths = {
        "requests": base / "seal_requests",
        "queue": base / "seal_queue",
        "done": base / "seal_done",
        "rejected": base / "seal_rejected",
        "dashboards": factory_root / "dashboards",
        "audit": factory_root / "artifacts" / "audit",
    }
    for path in paths.values():
        path.mkdir(parents=True, exist_ok=True)
    return paths


def _load_request(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _process_request(path: Path, paths: dict) -> None:
    payload = _load_request(path)
    ok, errors = validate_request(payload)
    request_id = str(payload.get("request_id", ""))
    timestamp = _now_iso()

    audit_path = paths["audit"] / "seal_inbox_audit_v1.jsonl"
    dashboard_path = paths["dashboards"] / "seal_inbox_v1.jsonl"

    def log(status: str, reason: str) -> None:
        entry = {
            "timestamp": timestamp,
            "request_id": request_id,
            "status": status,
            "reason": reason,
            "source": str(path),
        }
        _append_jsonl(audit_path, entry)
        _append_jsonl(dashboard_path, entry)

    done_path = paths["done"] / f"{request_id}.json"
    queue_path = paths["queue"] / f"{request_id}.json"
    rejected_path = paths["rejected"] / f"{request_id}.json"

    if request_id and (done_path.exists() or queue_path.exists()):
        log("SKIPPED", "IDEMPOTENT")
        return

    if not ok:
        rejected_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        log("REJECTED", "SCHEMA_INVALID")
        path.unlink(missing_ok=True)
        return

    queue_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    log("QUEUED", "OK")
    path.unlink(missing_ok=True)


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory seal inbox v1")
    parser.add_argument("--factory-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    paths = _ensure_dirs(factory_root)
    ready_files = sorted(paths["requests"].glob("*.ready.json"))

    for path in ready_files:
        _process_request(path, paths)

    print("SEAL_INBOX_VERSION=v1")
    print(f"SEAL_REQUESTS_FOUND={len(ready_files)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
