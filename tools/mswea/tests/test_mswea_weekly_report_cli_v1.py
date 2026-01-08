import json
import os
import subprocess
from pathlib import Path


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def test_weekly_report_cli_outputs(tmp_path: Path) -> None:
    artifacts_root = tmp_path / "artifacts"

    snapshot = {
        "schema_version": "snapshot_v1",
        "modules": [],
        "tasks": [],
    }
    _write(artifacts_root / "mswea" / "roadmap" / "snapshot_v1.json", snapshot)

    env = os.environ.copy()
    env["MSWEA_ARTIFACTS_ROOT"] = str(artifacts_root)

    result = subprocess.run(
        ["python3", "scripts/tools/mswea_weekly_report_v1.py"],
        cwd=Path.cwd(),
        capture_output=True,
        text=True,
        env=env,
        check=True,
    )

    output = result.stdout
    report_json = artifacts_root / "mswea" / "reports" / "weekly_report_v1.json"
    report_md = artifacts_root / "mswea" / "reports" / "weekly_report_v1.md"

    assert report_json.exists()
    assert report_md.exists()
    assert "weekly_report_json=" in output
    assert "weekly_report_md=" in output
