import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_bootstrap_wizard_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_bootstrap_wizard_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _write_registry(factory_root: Path) -> None:
    payload = {"factory_root": str(factory_root), "projects": []}
    (factory_root / "registry.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def _write_repo_scripts(repo_root: Path) -> None:
    scripts_dir = repo_root / "scripts" / "tools"
    scripts_dir.mkdir(parents=True, exist_ok=True)
    for name in [
        "mswea_factory_healthcheck_v1.py",
        "mswea_factory_dashboard_v2.py",
        "mswea_factory_decision_inbox_v1.py",
        "mswea_factory_decision_router_v1.py",
    ]:
        script_path = scripts_dir / name
        script_path.write_text("#!/usr/bin/env python3\nraise SystemExit(0)\n", encoding="utf-8")


def test_bootstrap_wizard_non_interactive(tmp_path: Path, capsys) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    _write_registry(factory_root)

    repo_root = tmp_path / "repo"
    _write_repo_scripts(repo_root)

    artifacts_root = tmp_path / "artifacts" / "demo"
    station_root = tmp_path / "station"

    result = module.main(
        [
            "--factory-root",
            str(factory_root),
            "--project-id",
            "demo",
            "--repo-root",
            str(repo_root),
            "--artifacts-root",
            str(artifacts_root),
            "--remote",
            "bshare",
            "--default-branch",
            "main",
            "--station-root",
            str(station_root),
            "--non-interactive",
        ]
    )
    assert result == 0

    registry = json.loads((factory_root / "registry.json").read_text(encoding="utf-8"))
    assert registry["projects"][0]["project_id"] == "demo"

    out = capsys.readouterr().out
    assert "WIZARD_MODE=NON_INTERACTIVE" in out
    assert "BOOTSTRAP_RESULT=PASS" in out
    assert "DASHBOARD_PATH=" in out
