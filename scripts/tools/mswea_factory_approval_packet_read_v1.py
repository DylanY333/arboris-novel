#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, Optional


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA approval packet read v1")
    parser.add_argument("--packet", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    packet_path = Path(args.packet).expanduser().resolve()
    payload = json.loads(packet_path.read_text(encoding="utf-8"))

    status = str(payload.get("status", "DEFERRED")).upper() or "DEFERRED"
    reason = str(payload.get("reason", ""))

    print(f"APPROVAL_STATUS={status}")
    print(f"APPROVAL_REASON={reason}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
