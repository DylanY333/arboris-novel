import json
import subprocess
import sys
from pathlib import Path


def _run_init(factory_root: Path) -> None:
    script = Path("scripts/tools/mswea_factory_init_v1.py")
    result = subprocess.run(
        [sys.executable, str(script), "--root", str(factory_root)],
        cwd=Path.cwd(),
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0


def _run_register(factory_root: Path, repo_root: Path, git_station_root: Path, artifacts_root: Path) -> subprocess.CompletedProcess:
    script = Path("scripts/tools/mswea_factory_register_project_v1.py")
    return subprocess.run(
        [
            sys.executable,
            str(script),
            "--factory-root",
            str(factory_root),
            "--project-id",
            "novel-system",
            "--repo-root",
            str(repo_root),
            "--git-station-root",
            str(git_station_root),
            "--artifacts-root",
            str(artifacts_root),
            "--remote",
            "bshare",
            "--default-branch",
            "main",
        ],
        cwd=Path.cwd(),
        capture_output=True,
        text=True,
    )


def test_factory_register_project_updates_registry(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    repo_root = tmp_path / "repo"
    git_station_root = tmp_path / "git_station"
    artifacts_root = tmp_path / "artifacts"

    repo_root.mkdir()
    git_station_root.mkdir()
    artifacts_root.mkdir()

    _run_init(factory_root)
    result = _run_register(factory_root, repo_root, git_station_root, artifacts_root)

    assert result.returncode == 0

    registry_path = factory_root / "registry.json"
    payload = json.loads(registry_path.read_text(encoding="utf-8"))
    assert payload["factory_root"] == str(factory_root.resolve())
    assert payload["projects"]
    entry = payload["projects"][0]
    assert entry["project_id"] == "novel-system"
    assert entry["repo_root"] == str(repo_root.resolve())
    assert entry["git_station_root"] == str(git_station_root.resolve())
    assert entry["artifacts_root"] == str(artifacts_root.resolve())
    assert entry["remote"] == "bshare"
    assert entry["default_branch"] == "main"
    assert entry["status"] == "active"
