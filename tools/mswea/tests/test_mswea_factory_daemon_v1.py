import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_daemon_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_daemon_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _write_registry(factory_root: Path, project: dict) -> None:
    payload = {"factory_root": str(factory_root), "projects": [project]}
    (factory_root / "registry.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def _write_stub(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "#!/usr/bin/env python3\nimport sys\nsys.exit(0)\n", encoding="utf-8"
    )


def test_daemon_oneshot(tmp_path: Path, capsys) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    artifacts_root = tmp_path / "artifacts" / "demo"

    _write_stub(repo_root / "scripts" / "tools" / "mswea_factory_healthcheck_v1.py")
    _write_stub(repo_root / "scripts" / "tools" / "mswea_local_exec_v1.py")
    _write_stub(repo_root / "scripts" / "tools" / "mswea_weekly_report_v1.py")

    _write_registry(
        factory_root,
        {
            "project_id": "demo-project",
            "repo_root": str(repo_root),
            "git_station_root": str(tmp_path / "station"),
            "artifacts_root": str(artifacts_root),
            "remote": "bshare",
            "default_branch": "main",
            "status": "active",
        },
    )

    result = module.main(["--factory-root", str(factory_root)])
    output = capsys.readouterr().out
    assert result == 0
    assert "DAEMON_MODE=ONESHOT" in output
    assert "PROJECTS_TOTAL=1" in output
    assert "PROJECTS_ACTIVE=1" in output
    assert "CYCLE_RESULT=" in output

    log_path = factory_root / "dashboards" / "daemon_log_v1.jsonl"
    assert log_path.exists()
