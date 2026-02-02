import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
COMPILER_PATH = ROOT / "scripts" / "tools" / "wave2_taskcard_to_codex_job_compiler_v1.py"


def load_compiler():
    spec = importlib.util.spec_from_file_location("w2_compiler", COMPILER_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_build_job_includes_gates_and_scope_defaults():
    c = load_compiler()
    task = {
        "task_id": "W2-99",
        "title": "Sample",
        "summary": "S",
        "project": "P",
        "type": "T",
        "depends_on": ["W2-01"],
    }

    job = c.build_job(task)

    assert job["task_id"] == "W2-99"
    assert job["scope_lock"]["allowed_paths"] == c.DEFAULT_ALLOWED_PATHS
    assert job["scope_lock"]["forbidden_paths"] == c.DEFAULT_FORBIDDEN_PATHS
    assert job["scope_lock"]["expected_outputs"] == []

    commands = job["gates_v1"]["commands"]
    assert commands["G0"] == "bash scripts/dev/wave2_gates.sh g0"
    assert commands["G3"] == "bash scripts/dev/wave2_gates.sh g3"
    assert job["gates_v1"]["order"] == ["G0", "G1", "G2", "G3"]

    assert set(job["evidence"].keys()) == {"G0", "G1", "G2", "G3"}
    assert all(
        job["evidence"][gate] == {"stdout_path": None, "exit_code": None, "diff": None, "receipt": None}
        for gate in ["G0", "G1", "G2", "G3"]
    )


def test_write_jobs_sorts_by_task_id(tmp_path):
    c = load_compiler()
    tasks = [
        {"task_id": "W2-03", "title": "t3"},
        {"task_id": "W2-01", "title": "t1"},
    ]

    written = c.write_jobs(tasks, tmp_path)
    assert written == 2

    files = sorted(p.name for p in tmp_path.glob("*.job.json"))
    assert files == ["W2-01.job.json", "W2-03.job.json"]

    payload = json.loads((tmp_path / "W2-01.job.json").read_text())
    assert payload["task_id"] == "W2-01"


def test_select_taskmap_prefers_latest_home(monkeypatch, tmp_path):
    c = load_compiler()
    home = tmp_path / "home"
    plane_dir = home / "plane_import"
    plane_dir.mkdir(parents=True)
    v1_map = plane_dir / "wave2_taskmap_v1.json"
    v1_map.write_text('{"tasks": [{"task_id": "W2-01"}]}')
    v3_map = plane_dir / "wave2_taskmap_v3.json"
    v3_map.write_text('{"tasks": [{"task_id": "W2-11"}]}')

    fallback_root = tmp_path / "repo"
    fallback_root.mkdir()
    (fallback_root / "wave2_taskmap_v1.json").write_text('{"tasks": ["noop"]}')

    monkeypatch.setenv("HOME", str(home))
    chosen_path, tasks = c.select_taskmap(fallback_root)
    assert chosen_path == v3_map
    assert tasks[0]["task_id"] == "W2-11"


def test_select_taskmap_falls_back_when_home_missing(monkeypatch, tmp_path):
    c = load_compiler()
    home = tmp_path / "home2"
    monkeypatch.setenv("HOME", str(home))

    fallback_root = tmp_path / "repo2"
    fallback_root.mkdir()
    fallback_map = fallback_root / "wave2_taskmap_v2.json"
    fallback_map.write_text('{"tasks": []}')

    chosen_path, tasks = c.select_taskmap(fallback_root)
    assert chosen_path == fallback_map
    assert tasks == []
