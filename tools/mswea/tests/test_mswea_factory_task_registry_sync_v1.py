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


def test_task_registry_sync_happy_path(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_task_registry_sync_v1.py"

    temp_repo = tmp_path / "repo"
    temp_factory = tmp_path / "factory"
    input_path = temp_repo / "task_registry" / "overall_task_map_v2.json"
    _write_json(
        input_path,
        {
            "schema": "mswea_task_map_v2",
            "source": "repo",
            "generated_from_tag": "unit-test-tag",
            "execution_policy": {"executable": False, "trigger_factory": False},
            "tracks": {"P0": ["FACTORY-090"]},
        },
    )

    result = _run(
        [
            "python3",
            str(script_path),
            "--factory-root",
            str(temp_factory),
            "--repo-root",
            str(temp_repo),
        ],
        cwd=repo_root,
    )

    output_path = temp_factory / "task_registry" / "overall_task_map_v2.json"
    assert result.returncode == 0, result.stdout
    assert "RESULT=PASS" in result.stdout
    assert f"REPO_INPUT_PATH={input_path}" in result.stdout
    assert f"FACTORY_OUTPUT_PATH={output_path}" in result.stdout
    assert output_path.exists()

    payload = json.loads(output_path.read_text(encoding="utf-8"))
    assert payload["schema"] == "mswea_task_map_v2"
    assert payload["source"] == "factory_runtime"
    assert payload["derived_from_repo_tag"] == "unit-test-tag"
    assert payload["execution_policy"]["trigger_factory"] is True
    assert payload["tracks"] == {"P0": ["FACTORY-090"]}

    assert not (temp_factory / "decision_inbox").exists()
    assert not (temp_factory / "decision_outbox").exists()


def test_task_registry_sync_fallback_path(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_task_registry_sync_v1.py"

    temp_repo = tmp_path / "repo"
    temp_factory = tmp_path / "factory"
    input_path = temp_repo / "task_registry" / "task_map_v1.json"
    _write_json(
        input_path,
        {
            "version": "v1",
            "status": "PLANNED",
            "executable": False,
            "tasks": ["FACTORY-073"],
        },
    )

    result = _run(
        [
            "python3",
            str(script_path),
            "--factory-root",
            str(temp_factory),
            "--repo-root",
            str(temp_repo),
        ],
        cwd=repo_root,
    )

    output_path = temp_factory / "task_registry" / "overall_task_map_v2.json"
    assert result.returncode == 0
    assert f"REPO_INPUT_PATH={input_path}" in result.stdout
    assert output_path.exists()

    payload = json.loads(output_path.read_text(encoding="utf-8"))
    assert payload["schema"] == "mswea_task_map_v1"
    assert payload["execution_policy"]["trigger_factory"] is True
    assert payload["tasks"] == ["FACTORY-073"]


def test_task_registry_sync_missing_both(tmp_path: Path) -> None:
    repo_root = _repo_root()
    script_path = repo_root / "scripts" / "tools" / "mswea_factory_task_registry_sync_v1.py"

    temp_repo = tmp_path / "repo"
    temp_repo.mkdir(parents=True, exist_ok=True)
    temp_factory = tmp_path / "factory"

    result = _run(
        [
            "python3",
            str(script_path),
            "--factory-root",
            str(temp_factory),
            "--repo-root",
            str(temp_repo),
        ],
        cwd=repo_root,
    )

    assert result.returncode == 2
    assert "RESULT=FAIL" in result.stdout
    assert "REASON_CODE=REPO_TASK_REGISTRY_MISSING" in result.stdout
    assert "REPO_INPUT_PATH=" in result.stdout
    assert f"FACTORY_OUTPUT_PATH={temp_factory / 'task_registry' / 'overall_task_map_v2.json'}" in result.stdout

    assert not (temp_factory / "decision_inbox").exists()
    assert not (temp_factory / "decision_outbox").exists()
