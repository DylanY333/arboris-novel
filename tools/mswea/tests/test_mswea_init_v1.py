import json
import subprocess
import sys
from pathlib import Path


def _run_init(repo_root: Path, project_root: Path):
    script = repo_root / "tools" / "mswea" / "bin" / "mswea_init_v1.py"
    return subprocess.run(
        [sys.executable, str(script), "--project-root", str(project_root)],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
    )


def test_mswea_init_creates_scaffold_and_respects_boundaries(tmp_path):
    repo_root = Path(__file__).resolve().parents[3]
    result = _run_init(repo_root, tmp_path)

    assert result.returncode == 0
    stdout = result.stdout
    assert "mswea_workspace_roots_guard_v1_run_all.sh" in stdout
    assert "mswea_legacy_boundary_guard_v1_run_all.sh" in stdout

    config_path = tmp_path / "tools" / "mswea_project" / "mswea_project_config_v1.json"
    readme_path = tmp_path / "tools" / "mswea_project" / "README.md"

    assert config_path.is_file()
    assert readme_path.is_file()

    payload = json.loads(config_path.read_text(encoding="utf-8"))
    assert {
        "project_root",
        "canonical_mswea_root",
        "legacy_harness_root",
        "created_at",
    }.issubset(payload.keys())

    assert list(payload.keys()) == sorted(payload.keys())

    assert (tmp_path / "artifacts" / "mswea").is_dir()
    assert (tmp_path / "docs" / "mswea").is_dir()

    docs_files = [path for path in (tmp_path / "docs").rglob("*") if path.is_file()]
    assert docs_files == []

    assert not (tmp_path / "runner").exists()
    assert not (tmp_path / "guards").exists()
    assert not (tmp_path / "main").exists()

    assert not (tmp_path / "tools" / "mini-swe-agent").exists()

    for created in tmp_path.rglob("*"):
        if created.is_file():
            assert "tools/mswea_project" in str(created)
