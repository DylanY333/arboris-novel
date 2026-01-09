#!/usr/bin/env python3
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO_ROOT = os.path.abspath(os.getcwd())
sys.path.insert(0, REPO_ROOT)

DEFAULT_CRON = "0 9 * * 1"


def _parse_iso(value: str) -> datetime | None:
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed


def build_cron_line(command: str, schedule: str = DEFAULT_CRON) -> str:
    return f"{schedule} {command}"


def _run_weekly_cli() -> bool:
    result = subprocess.run(
        ["python3", "scripts/tools/mswea_weekly_report_v1.py"],
        cwd=Path.cwd(),
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return False
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="MSWEA weekly scheduler adapter v1")
    parser.add_argument("--now", dest="now", default=os.environ.get("MSWEA_NOW", ""))
    parser.add_argument("--run", action="store_true", help="Run weekly report now")
    args = parser.parse_args()

    now_value = args.now.strip()
    if not now_value:
        print("AUTO_WEEKLY=BLOCKED")
        print("REASON=missing_now")
        return 0

    if _parse_iso(now_value) is None:
        print("AUTO_WEEKLY=BLOCKED")
        print("REASON=invalid_now")
        return 0

    cron_line = build_cron_line("python3 scripts/tools/mswea_weekly_report_v1.py")
    print(f"CRON_LINE={cron_line}")

    status = "PASS"
    if args.run:
        if not _run_weekly_cli():
            status = "BLOCKED"
    print(f"AUTO_WEEKLY={status}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
