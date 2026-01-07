import json
from pathlib import Path

from tools.mswea.mswea_core.closeout.generator_v1 import generate_closeout


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _make_policy_pack(job_dir: Path, state: str, blockers=None, summary_lines=None):
    policy_dir = job_dir / "policy_pack"
    policy_dir.mkdir(parents=True, exist_ok=True)
    _write_json(
        policy_dir / "pack_index.json",
        {
            "job_id": job_dir.name,
            "task_id": "TASK-1",
            "state": state,
            "blockers": blockers or [],
            "assumptions_triggered": [],
        },
    )
    pack_md = [
        "Policy Pack v1",
        f"JOB_ID={job_dir.name}, TASK_ID=TASK-1",
        f"RESULT={state}",
        "",
        "## Evidence refs",
        "- status.json",
        "",
        "## Next steps",
        "- review",
    ]
    (policy_dir / "pack.md").write_text("\n".join(pack_md) + "\n", encoding="utf-8")
    if summary_lines is not None:
        (policy_dir / "pack_summary.md").write_text("\n".join(summary_lines) + "\n", encoding="utf-8")


def test_closeout_pass_case(tmp_path):
    job_dir = tmp_path / "job-1"
    job_dir.mkdir()
    _make_policy_pack(job_dir, "PASS")

    result = generate_closeout(str(job_dir))

    assert result["decision_required"] is False
    closeout_dir = job_dir / "closeout"
    assert (closeout_dir / "closeout.md").exists()


def test_closeout_fail_case(tmp_path):
    job_dir = tmp_path / "job-2"
    job_dir.mkdir()
    _make_policy_pack(job_dir, "FAIL")

    result = generate_closeout(str(job_dir))

    assert result["decision_required"] is True
    assert result["recommended_actions"]


def test_closeout_blocked_case(tmp_path):
    job_dir = tmp_path / "job-3"
    job_dir.mkdir()
    _make_policy_pack(job_dir, "BLOCKED", blockers=["BLOCKED_BY_ENV_DRIFT"])

    result = generate_closeout(str(job_dir))

    assert result["blockers"] == ["BLOCKED_BY_ENV_DRIFT"]


def test_closeout_deterministic(tmp_path):
    job_dir = tmp_path / "job-4"
    job_dir.mkdir()
    _make_policy_pack(job_dir, "FAIL", summary_lines=["RESULT=FAIL", "- reason"])

    first = generate_closeout(str(job_dir))
    second = generate_closeout(str(job_dir))

    assert first == second
