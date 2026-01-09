import json
from pathlib import Path

import pytest

from tools.mswea.mswea_core.closeout.generator_v1 import generate_closeout


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def _setup_policy_pack(job_dir: Path) -> None:
    policy_dir = job_dir / "policy_pack"
    policy_dir.mkdir(parents=True, exist_ok=True)
    pack_index = {
        "job_id": job_dir.name,
        "task_id": "TASK-1",
        "state": "PASS",
        "blockers": [],
        "assumptions_triggered": [],
    }
    _write(policy_dir / "pack_index.json", pack_index)
    (policy_dir / "pack.md").write_text("# Pack\n\n## Next steps\n- ok\n", encoding="utf-8")


def test_weekly_closeout_stamp_pass(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    job_dir = tmp_path / "artifacts" / "mswea" / "tasks" / "job-1"
    _setup_policy_pack(job_dir)

    weekly_report = tmp_path / "artifacts" / "mswea" / "weekly" / "weekly_report_v1.md"
    weekly_report.parent.mkdir(parents=True, exist_ok=True)
    weekly_report.write_text("weekly report", encoding="utf-8")

    generate_closeout(str(job_dir))

    closeout_md = job_dir / "closeout" / "closeout.md"
    content = closeout_md.read_text(encoding="utf-8")
    assert "WEEKLY_REPORT_PATH=artifacts/mswea/weekly/weekly_report_v1.md" in content
    assert "WEEKLY_REPORT_STATUS=PASS" in content


def test_weekly_closeout_stamp_blocked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    job_dir = tmp_path / "artifacts" / "mswea" / "tasks" / "job-2"
    _setup_policy_pack(job_dir)

    generate_closeout(str(job_dir))

    closeout_md = job_dir / "closeout" / "closeout.md"
    content = closeout_md.read_text(encoding="utf-8")
    assert "WEEKLY_REPORT_PATH=" in content
    assert "WEEKLY_REPORT_STATUS=BLOCKED" in content
    assert "NEXT_STEP=run_mswea_weekly_report_v1" in content
