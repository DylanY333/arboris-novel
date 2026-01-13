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


def test_runtime_queue_builder_happy_path(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_runtime_queue_builder_v1.py"

    factory_root = tmp_path / "factory"
    input_path = factory_root / "task_registry" / "overall_task_map_v2.json"
    _write_json(
        input_path,
        {
            "schema": "mswea_task_map_v2",
            "tasks": [
                {
                    "task_id": "FACTORY-091-IMPL-001",
                    "status": "PLANNED",
                    "phase": "queue",
                    "priority": "P0",
                    "deps": [{"task_id": "FACTORY-090"}, "FACTORY-089"],
                    "executable": False,
                },
                {
                    "task_id": "FACTORY-092-IMPL-001",
                    "status": "PLANNED",
                    "phase": "queue",
                    "priority": "P1",
                    "deps": [],
                    "executable": False,
                },
                {
                    "task_id": "FACTORY-090-IMPL-001",
                    "status": "DONE",
                    "phase": "queue",
                    "priority": "P0",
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
            "2",
        ],
        repo_root,
    )

    output_path = factory_root / "task_registry" / "runtime_queue_v1.json"
    assert result.returncode == 0, result.stdout
    assert "RESULT=PASS" in result.stdout
    assert output_path.exists()

    payload = json.loads(output_path.read_text(encoding="utf-8"))
    candidates = payload["candidates"]
    assert len(candidates) == 2
    assert candidates[0]["task_id"] == "FACTORY-091-IMPL-001"
    assert candidates[0]["deps"] == ["FACTORY-090", "FACTORY-089"]
    assert candidates[0]["executable"] is False
    assert candidates[1]["task_id"] == "FACTORY-092-IMPL-001"

    assert not (factory_root / "decision_inbox").exists()
    assert not (factory_root / "decision_outbox").exists()
    assert not list(factory_root.rglob("*.ready.json"))


def test_runtime_queue_builder_missing_input(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_runtime_queue_builder_v1.py"

    factory_root = tmp_path / "factory"

    result = _run(
        [
            "python3",
            str(script_path),
            "--factory-root",
            str(factory_root),
        ],
        repo_root,
    )

    assert result.returncode == 2
    assert "RESULT=FAIL" in result.stdout
    assert "REASON_CODE=RUNTIME_TASK_REGISTRY_MISSING" in result.stdout


def test_runtime_queue_builder_invalid_json(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_runtime_queue_builder_v1.py"

    factory_root = tmp_path / "factory"
    input_path = factory_root / "task_registry" / "overall_task_map_v2.json"
    input_path.parent.mkdir(parents=True, exist_ok=True)
    input_path.write_text("{invalid json", encoding="utf-8")

    result = _run(
        [
            "python3",
            str(script_path),
            "--factory-root",
            str(factory_root),
        ],
        repo_root,
    )

    assert result.returncode == 1
    assert "RESULT=FAIL" in result.stdout
    assert "REASON_CODE=RUNTIME_TASK_REGISTRY_INVALID" in result.stdout
