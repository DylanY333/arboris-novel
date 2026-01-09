#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
from pathlib import Path

PLIST_NAME = "mswea_weekly_report_v1.plist"


def remove_plist(artifacts_root: Path) -> Path:
    plist_path = artifacts_root / "mswea" / "schedule" / "launchagent" / PLIST_NAME
    if plist_path.exists():
        plist_path.unlink()
    return plist_path


def main() -> int:
    parser = argparse.ArgumentParser(description="MSWEA weekly LaunchAgent uninstaller v1")
    parser.add_argument("--artifacts-root", dest="artifacts_root", default="")
    args = parser.parse_args()

    repo_root = Path(os.getcwd()).resolve()
    artifacts_root = Path(args.artifacts_root).resolve() if args.artifacts_root else repo_root / "artifacts"

    plist_path = remove_plist(artifacts_root)
    print(f"LAUNCHCTL_UNLOAD=launchctl unload {plist_path}")
    print(f"LAUNCHAGENT_PLIST={plist_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
