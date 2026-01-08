#!/usr/bin/env python3
from __future__ import annotations

import os
import sys
from pathlib import Path

REPO_ROOT = os.path.abspath(os.getcwd())
sys.path.insert(0, REPO_ROOT)

from tools.mswea.mswea_core.reports.weekly_report_builder_v1 import build_weekly_report


def main() -> int:
    artifacts_root = os.environ.get("MSWEA_ARTIFACTS_ROOT")
    report = build_weekly_report(artifacts_root=artifacts_root)
    artifacts_path = Path(artifacts_root) if artifacts_root else Path.cwd() / "artifacts"
    report_dir = artifacts_path / "mswea" / "reports"
    json_path = report_dir / "weekly_report_v1.json"
    md_path = report_dir / "weekly_report_v1.md"

    print(f"weekly_report_json={json_path}")
    print(f"weekly_report_md={md_path}")

    _ = report
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
