#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, Optional


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA approval packet render v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--descriptor-id", required=True)
    parser.add_argument("--risk-level", required=True)
    parser.add_argument("--summary", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    approvals_dir = factory_root / "dashboards" / "approvals"
    approvals_dir.mkdir(parents=True, exist_ok=True)

    approval_id = f"{args.task_id}-{args.descriptor_id}"
    payload = {
        "schema_version": "human_approval_packet_v1",
        "approval_id": approval_id,
        "task_id": args.task_id,
        "descriptor_id": args.descriptor_id,
        "risk_level": args.risk_level,
        "summary": args.summary,
        "status": "DEFERRED",
        "reason": "",
    }

    json_path = approvals_dir / f"{approval_id}.json"
    md_path = approvals_dir / f"{approval_id}.md"

    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    md_lines = [
        "# Human Approval Packet v1",
        "",
        f"APPROVAL_ID={approval_id}",
        f"TASK_ID={args.task_id}",
        f"DESCRIPTOR_ID={args.descriptor_id}",
        f"RISK_LEVEL={args.risk_level}",
        f"STATUS={payload['status']}",
        "",
        "## Summary",
        args.summary,
        "",
        "## Decision",
        "- APPROVE",
        "- REJECT",
        "- DEFER",
        "",
        "## Reason",
        payload["reason"],
    ]
    md_path.write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print(f"APPROVAL_PACKET_ID={approval_id}")
    print(f"APPROVAL_PACKET_PATH={json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
