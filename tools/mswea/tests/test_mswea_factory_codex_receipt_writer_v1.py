import json
import subprocess
from pathlib import Path


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=False)


def _repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in [here] + list(here.parents):
        if (parent / "scripts" / "tools").exists() and (parent / "AGENTS.md").exists():
            return parent
    raise RuntimeError("repo root not found")


def _write_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def test_codex_receipt_writer_creates_receipt(tmp_path: Path) -> None:
    repo_root = _repo_root()
    tool_path = repo_root / "scripts" / "tools" / "mswea_factory_codex_receipt_writer_v1.py"

    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    job_packet_path = factory_root / "decision_inbox" / "codex_fix_jobs" / "job-101.json"
    job_packet = {
        "schema_version": "codex_job_packet_v1",
        "job_id": "job-101",
        "task_id": "FACTORY-101",
        "request_id": "REQ-101",
        "status": "RUNNING",
        "input": {
            "mode": "TASKCARD_EXEC_IMPL",
            "scope_lock": ["docs/mswea/contracts/codex_job_packet_ssot_v1.md"],
            "required_outputs": ["changes.cached.patch", "evidence.stdout", "status.json", "handoff.json"],
        },
    }
    _write_json(job_packet_path, job_packet)

    result_path = tmp_path / "result.json"
    result_payload = {
        "status": "DONE",
        "exit_code": 0,
        "started_at": "2025-01-15T12:30:00Z",
        "finished_at": "2025-01-15T12:31:00Z",
        "artifacts": {
            "stdout": "artifacts/codex_jobs/job-101/stdout.txt",
            "patch": "artifacts/codex_jobs/job-101/patch.diff",
        },
    }
    _write_json(result_path, result_payload)

    result = _run(
        [
            "python3",
            str(tool_path),
            "--factory-root",
            str(factory_root),
            "--job-packet",
            str(job_packet_path),
            "--result-json",
            str(result_path),
        ],
        repo_root,
    )

    assert result.returncode == 0

    receipt_path = factory_root / "decision_outbox" / "receipts" / "FACTORY-101.receipt.json"
    assert receipt_path.exists()

    receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
    assert receipt["schema_version"] == "codex_cli_receipt_v1"
    assert receipt["job_id"] == "job-101"
    assert receipt["task_id"] == "FACTORY-101"
    assert receipt["request_id"] == "REQ-101"
    assert receipt["status"] == "DONE"
    assert receipt["exit_code"] == 0
    assert receipt["started_at"] == result_payload["started_at"]
    assert receipt["finished_at"] == result_payload["finished_at"]
    assert receipt["artifacts"]["stdout"] == result_payload["artifacts"]["stdout"]
    assert receipt["artifacts"]["patch"] == result_payload["artifacts"]["patch"]
    assert receipt["retry"] == {}
    assert receipt["dead_letter"] == {}
