import json
from pathlib import Path

from tools.mswea.mswea_core.policy_pack.compiler_v1 import compile_policy_pack


def _write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _make_job_dir(tmp_path: Path) -> Path:
    job_dir = tmp_path / "job-123"
    job_dir.mkdir(parents=True)
    return job_dir


def test_policy_pack_compiler_happy_path(tmp_path):
    job_dir = _make_job_dir(tmp_path)
    _write_json(
        job_dir / "status.json",
        {"job_id": job_dir.name, "state": "PASS", "exit_code": 0},
    )
    _write_json(
        job_dir / "handoff.json",
        {
            "task_id": "TASK-1",
            "job_id": job_dir.name,
            "state": "PASS",
            "blockers": [],
            "next_steps": ["do x"],
        },
    )
    (job_dir / "evidence.stdout").write_text("ok", encoding="utf-8")
    (job_dir / "changes.cached.patch").write_text("", encoding="utf-8")
    policy_dir = job_dir / "policy_pack"
    policy_dir.mkdir()
    _write_json(policy_dir / "run_summary.json", {"result": "PASS"})
    (policy_dir / "run_summary.md").write_text("summary", encoding="utf-8")

    result = compile_policy_pack(str(job_dir))

    pack_index = policy_dir / "pack_index.json"
    pack_md = policy_dir / "pack.md"
    pack_summary = policy_dir / "pack_summary.md"

    assert pack_index.exists()
    assert pack_md.exists()
    assert pack_summary.exists()

    assert result["schema_version"] == "policy_pack_v1"
    assert result["state"] == "PASS"
    assert "status_json" in result["evidence_refs"]


def test_policy_pack_compiler_missing_files(tmp_path):
    job_dir = _make_job_dir(tmp_path)
    _write_json(job_dir / "status.json", {"job_id": job_dir.name, "state": "PASS"})
    _write_json(
        job_dir / "handoff.json",
        {"task_id": "TASK-1", "job_id": job_dir.name, "state": "PASS", "blockers": [], "next_steps": ["ok"]},
    )

    result = compile_policy_pack(str(job_dir))
    evidence_refs = result["evidence_refs"]
    assert evidence_refs["evidence_stdout"] == ""
    assert evidence_refs["changes_patch"] == ""


def test_policy_pack_compiler_deterministic(tmp_path):
    job_dir = _make_job_dir(tmp_path)
    _write_json(
        job_dir / "status.json",
        {"job_id": job_dir.name, "state": "PASS", "exit_code": 0},
    )
    _write_json(
        job_dir / "handoff.json",
        {
            "task_id": "TASK-1",
            "job_id": job_dir.name,
            "state": "PASS",
            "blockers": [],
            "next_steps": ["do x"],
        },
    )

    first = compile_policy_pack(str(job_dir))
    second = compile_policy_pack(str(job_dir))

    assert first == second


def test_policy_pack_compiler_blocked_state(tmp_path):
    job_dir = _make_job_dir(tmp_path)
    _write_json(
        job_dir / "handoff.json",
        {
            "task_id": "TASK-1",
            "job_id": job_dir.name,
            "state": "BLOCKED",
            "blockers": ["BLOCKED_BY_ENV_DRIFT"],
            "next_steps": ["fix environment"],
        },
    )

    result = compile_policy_pack(str(job_dir))
    assert result["state"] == "BLOCKED"
    assert "BLOCKED_BY_ENV_DRIFT" in result["blockers"]
