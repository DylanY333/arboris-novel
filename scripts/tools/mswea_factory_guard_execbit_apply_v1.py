#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import re
import stat
from pathlib import Path
from typing import Iterable, List, Optional


_FACTORY_GUARD_RE = re.compile(r"^scripts/guards/mswea_factory_[A-Za-z0-9_-]+_v[0-9]+_run_all\.sh$")
_GLOB_CHARS = set("*?[]")


def _has_glob(value: str) -> bool:
    return any(char in value for char in _GLOB_CHARS)


def _validate_paths(paths: List[str]) -> Optional[str]:
    if not paths:
        return "PATH_MISSING"
    for path in paths:
        if _has_glob(path):
            return "GLOB_NOT_ALLOWED"
        if not _FACTORY_GUARD_RE.match(path):
            return "NON_FACTORY_GUARD"
        if not Path(path).exists():
            return "PATH_MISSING"
    return None


def _apply_exec_bit(path: Path) -> bool:
    mode = path.stat().st_mode
    new_mode = mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH
    if new_mode == mode:
        return False
    os.chmod(path, new_mode)
    return True


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory guard exec-bit apply v1")
    parser.add_argument("paths", nargs="+", help="Explicit guard script paths (no glob).")
    parser.add_argument("--apply", action="store_true", default=False, help="Apply chmod +x.")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    error = _validate_paths(args.paths)
    if error:
        print("RESULT=FAIL")
        print(f"REASON_CODE={error}")
        print("DRY_RUN=1")
        print("UPDATED_COUNT=0")
        return 1

    updated = 0
    for raw in args.paths:
        path = Path(raw)
        if args.apply:
            if _apply_exec_bit(path):
                updated += 1

    dry_run = 0 if args.apply else 1
    print("RESULT=PASS")
    print("REASON_CODE=OK")
    print(f"DRY_RUN={dry_run}")
    print(f"UPDATED_COUNT={updated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
