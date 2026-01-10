import importlib.util
import sys
import json
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_launchagent_gen_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_launchagent_gen_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _write_registry(path: Path, projects: list) -> None:
    payload = {"factory_root": str(path.parent), "projects": projects}
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_launchagent_output_healthcheck_only(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    registry_path = factory_root / "registry.json"

    repo_root = tmp_path / "repo"
    repo_root.mkdir()

    _write_registry(
        registry_path,
        [
            {
                "project_id": "novel-system",
                "repo_root": str(repo_root),
                "git_station_root": "/tmp/station",
                "artifacts_root": "/tmp/artifacts",
                "remote": "bshare",
                "default_branch": "main",
                "status": "active",
            }
        ],
    )

    entries = module._build_entries(factory_root)
    lines = module._render_lines(factory_root, entries)
    output = "\n".join(lines)

    assert "FACTORY_ROOT=" in output
    assert "PROJECTS_ACTIVE=1" in output
    assert "LAUNCHAGENT_COUNT=1" in output
    assert "PRINT_ONLY=1" in output
    assert "PLIST_NAME=mswea.novel-system.healthcheck.v1.plist" in output
    assert (
        "EXEC_CMD=python3 "
        f"{repo_root}/scripts/tools/mswea_factory_healthcheck_v1.py --factory-root {factory_root}"
    ) in output


def test_launchagent_output_includes_weekly(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    registry_path = factory_root / "registry.json"

    repo_root = tmp_path / "repo"
    weekly_script = repo_root / "scripts" / "tools" / "mswea_weekly_report_v1.py"
    weekly_script.parent.mkdir(parents=True, exist_ok=True)
    weekly_script.write_text("#!/usr/bin/env python3\n", encoding="utf-8")

    _write_registry(
        registry_path,
        [
            {
                "project_id": "novel-system",
                "repo_root": str(repo_root),
                "git_station_root": "/tmp/station",
                "artifacts_root": "/tmp/artifacts",
                "remote": "bshare",
                "default_branch": "main",
                "status": "active",
            }
        ],
    )

    entries = module._build_entries(factory_root)
    lines = module._render_lines(factory_root, entries)
    output = "\n".join(lines)

    assert "PROJECTS_ACTIVE=1" in output
    assert "LAUNCHAGENT_COUNT=2" in output
    assert "PLIST_NAME=mswea.novel-system.weekly_report.v1.plist" in output
    assert f"EXEC_CMD=python3 {weekly_script}" in output


def test_launchagent_skips_inactive(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    registry_path = factory_root / "registry.json"

    repo_root = tmp_path / "repo"
    repo_root.mkdir()

    _write_registry(
        registry_path,
        [
            {
                "project_id": "paused-project",
                "repo_root": str(repo_root),
                "git_station_root": "/tmp/station",
                "artifacts_root": "/tmp/artifacts",
                "remote": "bshare",
                "default_branch": "main",
                "status": "paused",
            }
        ],
    )

    entries = module._build_entries(factory_root)
    lines = module._render_lines(factory_root, entries)
    output = "\n".join(lines)

    assert "PROJECTS_ACTIVE=0" in output
    assert "LAUNCHAGENT_COUNT=0" in output
