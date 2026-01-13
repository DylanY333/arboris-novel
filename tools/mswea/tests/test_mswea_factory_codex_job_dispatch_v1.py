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


def test_codex_job_dispatch_idempotent(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_codex_job_dispatch_v1.py"

    factory_root = tmp_path / "factory"
    queue_path = factory_root / "task_registry" / "runtime_queue_v1.json"
    _write_json(
        queue_path,
        {
            "schema": "mswea_runtime_queue_v1",
            "candidates": [
                {
                    "task_id": "FACTORY-091-IMPL-001",
                    "mode": "TASKCARD_EXEC_IMPL",
                    "scope_lock": ["scripts/tools/mswea_factory_runtime_queue_builder_v1.py"],
                },
                {
                    "task_id": "FACTORY-092-IMPL-001",
                    "mode": "TASKCARD_EXEC_IMPL",
                    "scope_lock": ["scripts/tools/mswea_factory_codex_job_dispatch_v1.py"],
                },
            ],
        },
    )

    result = _run(
        [
            "python3",
            str(script_path),
            "--factory-root",
            str(factory_root),
            "--next-batch-size",
            "5",
        ],
        repo_root,
    )

    jobs_dir = factory_root / "decision_inbox" / "codex_jobs"
    job_paths = sorted(jobs_dir.glob("*.json"))
    assert result.returncode == 0
    assert len(job_paths) == 2

    job_payload = json.loads(job_paths[0].read_text(encoding="utf-8"))
    assert set(job_payload.keys()) == {"job_id", "task_id", "mode", "scope_lock", "required_outputs"}
    assert "seal_requests" not in job_payload

    second = _run(
        [
            "python3",
            str(script_path),
            "--factory-root",
            str(factory_root),
        ],
        repo_root,
    )
    assert second.returncode == 0
    assert len(list(jobs_dir.glob("*.json"))) == 2

    assert not (factory_root / "decision_outbox").exists()
    assert not list(factory_root.rglob("*.ready.json"))


def test_codex_job_dispatch_missing_queue(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_codex_job_dispatch_v1.py"

    factory_root = tmp_path / "factory"

    result = _run(
        ["python3", str(script_path), "--factory-root", str(factory_root)],
        repo_root,
    )

    assert result.returncode == 2
    assert "RESULT=FAIL" in result.stdout
    assert "REASON_CODE=RUNTIME_QUEUE_MISSING" in result.stdout


def test_codex_job_dispatch_invalid_queue(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_codex_job_dispatch_v1.py"

    factory_root = tmp_path / "factory"
    queue_path = factory_root / "task_registry" / "runtime_queue_v1.json"
    queue_path.parent.mkdir(parents=True, exist_ok=True)
    queue_path.write_text("{invalid json", encoding="utf-8")

    result = _run(
        ["python3", str(script_path), "--factory-root", str(factory_root)],
        repo_root,
    )

    assert result.returncode == 1
    assert "RESULT=FAIL" in result.stdout
    assert "REASON_CODE=RUNTIME_QUEUE_INVALID" in result.stdout
