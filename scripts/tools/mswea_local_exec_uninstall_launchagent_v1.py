#!/usr/bin/env python3
from __future__ import annotations

import os
from pathlib import Path


def main() -> int:
    repo_root = Path(os.getcwd())
    plist_path = repo_root / "artifacts" / "mswea" / "local_exec" / "schedule" / "mswea_local_exec_v1.plist"
    if plist_path.exists():
        plist_path.unlink()

    print("launchctl unload -w \"${HOME}/Library/LaunchAgents/mswea_local_exec_v1.plist\"")
    print("PRINT_ONLY=1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
