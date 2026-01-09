#!/usr/bin/env python3
from __future__ import annotations

import os
import plistlib
from pathlib import Path


def build_plist(repo_root: Path) -> dict:
    return {
        "Label": "mswea.weekly.local.exec.v1",
        "ProgramArguments": [
            "python3",
            str(repo_root / "scripts" / "tools" / "mswea_local_exec_v1.py"),
        ],
        "StartInterval": 3600,
        "RunAtLoad": False,
        "StandardOutPath": str(repo_root / "artifacts" / "mswea" / "local_exec" / "schedule" / "launchagent.out"),
        "StandardErrorPath": str(repo_root / "artifacts" / "mswea" / "local_exec" / "schedule" / "launchagent.err"),
    }


def main() -> int:
    repo_root = Path(os.getcwd())
    artifacts_root = repo_root / "artifacts" / "mswea" / "local_exec" / "schedule"
    artifacts_root.mkdir(parents=True, exist_ok=True)
    plist_path = artifacts_root / "mswea_local_exec_v1.plist"

    plist_data = build_plist(repo_root)
    with plist_path.open("wb") as handle:
        plistlib.dump(plist_data, handle)

    print(f"PLIST_PATH={plist_path}")
    print("launchctl load -w \"${HOME}/Library/LaunchAgents/mswea_local_exec_v1.plist\"")
    print("launchctl unload -w \"${HOME}/Library/LaunchAgents/mswea_local_exec_v1.plist\"")
    print("PRINT_ONLY=1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
