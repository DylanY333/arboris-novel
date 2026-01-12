#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, Optional


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory conflict packet v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--request-id", required=True)
    parser.add_argument("--reason-code", required=True)
    parser.add_argument("--patch-path", required=True)
    parser.add_argument("--conflict-file", action="append", default=[])
    parser.add_argument("--suggested-action", action="append", default=[])
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    packet_dir = factory_root / "decision_inbox" / "conflicts" / args.request_id
    packet_dir.mkdir(parents=True, exist_ok=True)

    patch_path = Path(args.patch_path)
    patch_content = patch_path.read_text(encoding="utf-8") if patch_path.exists() else ""

    payload = {
        "schema_version": "conflict_packet_v1",
        "request_id": args.request_id,
        "reason_code": args.reason_code,
        "conflict_files": args.conflict_file,
        "suggested_actions": args.suggested_action or ["MANUAL"],
    }
    _write_json(packet_dir / "conflict_packet.json", payload)
    (packet_dir / "patch_content.patch").write_text(patch_content, encoding="utf-8")
    _write_json(packet_dir / "conflict_files.json", {"files": args.conflict_file})

    print(f"CONFLICT_PACKET_PATH={packet_dir}")
    print(f"NEXT_ACTION={payload['suggested_actions'][0]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
