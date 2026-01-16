import json
import subprocess
from pathlib import Path


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=False)


def _repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in [here] + list(here.parents):
        if (parent / "AGENTS.md").exists() and (parent / "scripts" / "guards").exists():
            return parent
    raise RuntimeError("repo root not found")


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def test_fix_job_emitter_creates_packet(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_fix_job_emitter_v1.py"

    factory_root = tmp_path / "factory"
    fail_dir = factory_root / "decision_outbox" / "codex_results_fail"
    payload = {
        "job_id": "job-fail",
        "task_id": "FACTORY-099",
        "request_id": "REQ-099",
        "intake_status": "FAIL",
        "reason_code": "CODEX_PASTE_REQUEST_FORBIDDEN",
        "scope_lock": ["docs/mswea/contracts/taskcard_renderer_ssot_v1.md"],
    }
    _write_json(fail_dir / "job-fail.result.json", payload)

    result = _run(
        [
            "python3",
            str(script_path),
            "--factory-root",
            str(factory_root),
        ],
        repo_root,
    )
    assert result.returncode == 0

    outbox_dir = factory_root / "decision_inbox" / "codex_jobs"
    job_files = sorted(outbox_dir.glob("*.json"))
    assert len(job_files) == 1

    job_payload = json.loads(job_files[0].read_text(encoding="utf-8"))
    assert job_payload["schema_version"] == "codex_job_packet_v1"
    assert job_payload["status"] == "PENDING"
    assert job_payload["task_id"] == "FACTORY-099"
    assert job_payload["request_id"] == "REQ-099"
    assert job_payload["job_id"] == job_files[0].stem
    assert len(job_payload["job_id"]) == 16

    job_input = job_payload["input"]
    assert job_input["mode"] == "TASKCARD_EXEC_IMPL"
    assert job_input["scope_lock"] == payload["scope_lock"]
    assert job_input["required_outputs"] == [
        "changes.cached.patch",
        "evidence.stdout",
        "status.json",
        "handoff.json",
    ]
    assert job_input["fix_instructions"].startswith("rewrite response")
    assert job_input["reason_code"] == "CODEX_PASTE_REQUEST_FORBIDDEN"
    assert "source_result" in job_input

    result2 = _run(
        [
            "python3",
            str(script_path),
            "--factory-root",
            str(factory_root),
        ],
        repo_root,
    )
    assert result2.returncode == 0
    job_files_second = sorted(outbox_dir.glob("*.json"))
    assert [path.name for path in job_files_second] == [path.name for path in job_files]
