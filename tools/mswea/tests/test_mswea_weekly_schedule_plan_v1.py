import subprocess
from pathlib import Path


def test_weekly_schedule_plan_deterministic(tmp_path: Path) -> None:
    repo_root = tmp_path / "repo"
    artifacts_root = tmp_path / "artifacts"
    repo_root.mkdir(parents=True)

    def run_plan() -> str:
        result = subprocess.run(
            [
                "python3",
                "scripts/tools/mswea_weekly_schedule_plan_v1.py",
                "--repo-root",
                str(repo_root),
                "--artifacts-root",
                str(artifacts_root),
            ],
            cwd=Path.cwd(),
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout

    first_out = run_plan()
    first_content = (artifacts_root / "mswea" / "schedule" / "weekly_cron_v1.txt").read_text(
        encoding="utf-8"
    )
    second_out = run_plan()
    second_content = (artifacts_root / "mswea" / "schedule" / "weekly_cron_v1.txt").read_text(
        encoding="utf-8"
    )

    assert first_out == second_out
    assert first_content == second_content
    assert "mswea_weekly_report_v1.py" in first_content
