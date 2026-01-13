#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Optional


def _resolve_factory_root(value: str) -> Optional[Path]:
    if not value or value.strip() == "":
        return None
    path = Path(value).expanduser().resolve()
    if not path.is_absolute():
        return None
    if not path.exists():
        return None
    if not os.access(path, os.W_OK):
        return None
    return path


def _append_jsonl(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(payload, sort_keys=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(f"{line}\n")


def _write_receipt(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(f"{path.name}.tmp")
    tmp_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp_path.replace(path)


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory receipt router v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--status", choices=["success", "fail"], required=True)
    parser.add_argument("--reason-code")
    parser.add_argument("--no-dashboards", action="store_true", default=False)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = _resolve_factory_root(args.factory_root)
    if factory_root is None:
        print("RESULT=FAIL")
        print("REASON_CODE=FACTORY_ROOT_INVALID")
        print("RECEIPT_PATH=")
        return 2

    receipt_path = ""
    if args.status == "fail":
        if not args.reason_code:
            print("RESULT=FAIL")
            print("REASON_CODE=REASON_CODE_REQUIRED")
            print("RECEIPT_PATH=")
            return 1
        receipt_dir = factory_root / "decision_outbox" / "receipts"
        receipt_file = receipt_dir / f"{args.task_id}.receipt.json"
        payload = {
            "schema_version": "receipt_router_v1",
            "RECEIPT_KIND": "FAIL_ONLY",
            "TASK_ID": args.task_id,
            "REASON_CODE": args.reason_code,
            "status": "fail",
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }
        _write_receipt(receipt_file, payload)
        receipt_path = str(receipt_file)

    if not args.no_dashboards:
        dashboard_path = factory_root / "dashboards" / "receipt_router_v1.jsonl"
        _append_jsonl(
            dashboard_path,
            {
                "task_id": args.task_id,
                "status": args.status,
                "reason_code": args.reason_code or "",
                "timestamp": datetime.now(timezone.utc).isoformat(),
            },
        )

    print("RESULT=PASS")
    print("REASON_CODE=OK")
    print(f"RECEIPT_PATH={receipt_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
