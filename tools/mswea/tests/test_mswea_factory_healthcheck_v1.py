import json
import os
import stat
import subprocess
import sys
from pathlib import Path


def _write_registry(factory_root: Path, project: dict) -> None:
    payload = {"factory_root": str(factory_root), "projects": [project]}
    registry_path = factory_root / "registry.json"
    registry_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def _write_guard(repo_root: Path, exit_code: int) -> None:
    guard_path = repo_root / "scripts" / "guards" / "mswea_gov_preflight_entry_v1_run_all.sh"
    guard_path.parent.mkdir(parents=True, exist_ok=True)
    guard_path.write_text(f"#!/usr/bin/env bash\nexit {exit_code}\n", encoding="utf-8")
    guard_path.chmod(guard_path.stat().st_mode | stat.S_IEXEC)


def _write_local_exec(repo_root: Path, stdout: str) -> None:
    tool_path = repo_root / "scripts" / "tools" / "mswea_local_exec_v1.py"
    tool_path.parent.mkdir(parents=True, exist_ok=True)
    tool_path.write_text(
        "#!/usr/bin/env python3\n"
        "print('''" + stdout + "''')\n",
        encoding="utf-8",
    )
    tool_path.chmod(tool_path.stat().st_mode | stat.S_IEXEC)


def _run_healthcheck(factory_root: Path) -> subprocess.CompletedProcess:
    script = Path("scripts/tools/mswea_factory_healthcheck_v1.py")
    env = os.environ.copy()
    return subprocess.run(
        [sys.executable, str(script), "--factory-root", str(factory_root)],
        cwd=Path.cwd(),
        capture_output=True,
        text=True,
        env=env,
    )


def test_factory_healthcheck_ready(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    repo_root = tmp_path / "repo"
    git_station_root = tmp_path / "git_station"
    artifacts_root = tmp_path / "artifacts"

    (git_station_root / ".git").mkdir(parents=True)
    _write_guard(repo_root, 0)
    _write_local_exec(repo_root, "LOCAL_EXEC_PREFLIGHT=OK")

    project = {
        "project_id": "novel-system",
        "repo_root": str(repo_root.resolve()),
        "git_station_root": str(git_station_root.resolve()),
        "artifacts_root": str(artifacts_root.resolve()),
        "remote": "bshare",
        "default_branch": "main",
        "status": "active",
    }
    factory_root.mkdir(parents=True)
    _write_registry(factory_root, project)

    result = _run_healthcheck(factory_root)
    assert result.returncode == 0

    dashboard = factory_root / "dashboards" / "factory_status_v1.md"
    content = dashboard.read_text(encoding="utf-8")
    assert "novel-system   READY" in content


def test_factory_healthcheck_blocked_by_git_write(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    repo_root = tmp_path / "repo"
    git_station_root = tmp_path / "git_station"
    artifacts_root = tmp_path / "artifacts"

    (git_station_root / ".git").mkdir(parents=True)
    _write_guard(repo_root, 0)
    _write_local_exec(
        repo_root,
        "LOCAL_EXEC_PREFLIGHT=BLOCKED\nBLOCKED_BY_GIT_WRITE=1",
    )

    project = {
        "project_id": "novel-system",
        "repo_root": str(repo_root.resolve()),
        "git_station_root": str(git_station_root.resolve()),
        "artifacts_root": str(artifacts_root.resolve()),
        "remote": "bshare",
        "default_branch": "main",
        "status": "active",
    }
    factory_root.mkdir(parents=True)
    _write_registry(factory_root, project)

    result = _run_healthcheck(factory_root)
    assert result.returncode == 0

    dashboard = factory_root / "dashboards" / "factory_status_v1.md"
    content = dashboard.read_text(encoding="utf-8")
    assert "novel-system   BLOCKED" in content
    assert "GIT_WRITE_LOCK" in content
