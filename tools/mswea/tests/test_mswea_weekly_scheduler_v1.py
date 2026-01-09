import os
import subprocess
from pathlib import Path


def test_weekly_scheduler_outputs_cron_and_pass(tmp_path: Path) -> None:
    env = os.environ.copy()
    env["MSWEA_NOW"] = "2025-01-08T09:00:00Z"

    result = subprocess.run(
        ["python3", "scripts/tools/mswea_weekly_scheduler_v1.py"],
        cwd=Path.cwd(),
        capture_output=True,
        text=True,
        env=env,
        check=True,
    )

    output = result.stdout
    assert "CRON_LINE=" in output
    assert "AUTO_WEEKLY=PASS" in output


def test_weekly_scheduler_blocked_without_now(tmp_path: Path) -> None:
    env = os.environ.copy()
    env.pop("MSWEA_NOW", None)

    result = subprocess.run(
        ["python3", "scripts/tools/mswea_weekly_scheduler_v1.py"],
        cwd=Path.cwd(),
        capture_output=True,
        text=True,
        env=env,
        check=True,
    )

    output = result.stdout
    assert "AUTO_WEEKLY=BLOCKED" in output
    assert "REASON=missing_now" in output
