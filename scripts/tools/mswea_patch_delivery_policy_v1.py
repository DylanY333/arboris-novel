#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path
from typing import Iterable, Optional


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA patch delivery policy v1")
    parser.add_argument("--patch-path", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    patch_path = Path(args.patch_path)
    if not patch_path.exists():
        print("RESULT=REJECT")
        print("REASON_CODE=patch_missing")
        return 1
    if not patch_path.name.endswith(".format.patch"):
        print("RESULT=REJECT")
        print("REASON_CODE=patch_not_format_patch")
        return 1
    print("RESULT=ACCEPT")
    print("REASON_CODE=ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
