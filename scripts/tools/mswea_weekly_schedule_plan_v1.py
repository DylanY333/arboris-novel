#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
from pathlib import Path

DEFAULT_CRON = "0 9 * * 1"


def build_cron_line(repo_root: Path) -> str:
    return f"{DEFAULT_CRON} cd {repo_root} && python3 scripts/tools/mswea_weekly_report_v1.py"


def write_schedule_plan(repo_root: Path, artifacts_root: Path) -> Path:
    schedule_root = artifacts_root / "mswea" / "schedule"
    schedule_root.mkdir(parents=True, exist_ok=True)
    cron_path = schedule_root / "weekly_cron_v1.txt"
    cron_line = build_cron_line(repo_root)

    cron_path.write_text(
        f"{cron_line}\nNEXT_STEP=install_schedule_with_mswea_weekly_install_launchagent_v1\n",
        encoding="utf-8",
    )
    return cron_path


def main() -> int:
    parser = argparse.ArgumentParser(description="MSWEA weekly schedule plan v1")
    parser.add_argument("--repo-root", dest="repo_root", default=os.getcwd())
    parser.add_argument("--artifacts-root", dest="artifacts_root", default="")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    artifacts_root = Path(args.artifacts_root).resolve() if args.artifacts_root else repo_root / "artifacts"

    cron_path = write_schedule_plan(repo_root, artifacts_root)
    print(f"WEEKLY_CRON_PATH={cron_path}")
    print("NEXT_STEP=install_schedule_with_mswea_weekly_install_launchagent_v1")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
