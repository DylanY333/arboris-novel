#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import plistlib
from pathlib import Path

PLIST_NAME = "mswea_weekly_report_v1.plist"
LABEL = "mswea.weekly.report.v1"


def build_plist(repo_root: Path) -> dict:
    return {
        "Label": LABEL,
        "ProgramArguments": [
            "python3",
            "scripts/tools/mswea_weekly_report_v1.py",
        ],
        "WorkingDirectory": str(repo_root),
        "StartCalendarInterval": {"Weekday": 1, "Hour": 9, "Minute": 0},
        "StandardOutPath": str(repo_root / "artifacts" / "mswea" / "schedule" / "weekly_launchagent_stdout.log"),
        "StandardErrorPath": str(repo_root / "artifacts" / "mswea" / "schedule" / "weekly_launchagent_stderr.log"),
    }


def write_plist(repo_root: Path, artifacts_root: Path) -> Path:
    target_dir = artifacts_root / "mswea" / "schedule" / "launchagent"
    target_dir.mkdir(parents=True, exist_ok=True)
    plist_path = target_dir / PLIST_NAME
    payload = build_plist(repo_root)
    with plist_path.open("wb") as handle:
        plistlib.dump(payload, handle)
    return plist_path


def main() -> int:
    parser = argparse.ArgumentParser(description="MSWEA weekly LaunchAgent installer v1")
    parser.add_argument("--repo-root", dest="repo_root", default=os.getcwd())
    parser.add_argument("--artifacts-root", dest="artifacts_root", default="")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    artifacts_root = Path(args.artifacts_root).resolve() if args.artifacts_root else repo_root / "artifacts"

    plist_path = write_plist(repo_root, artifacts_root)
    print(f"LAUNCHAGENT_PLIST={plist_path}")
    print(f"LAUNCHCTL_LOAD=launchctl load {plist_path}")
    print(f"LAUNCHCTL_UNLOAD=launchctl unload {plist_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
