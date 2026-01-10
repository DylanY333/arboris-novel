import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_decision_router_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_decision_router_v1", path)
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


def test_router_outputs(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    _write_registry(
        factory_root,
        {
            "project_id": "demo-1",
            "repo_root": "/tmp/repo1",
            "git_station_root": "/tmp/station1",
            "artifacts_root": "/tmp/artifacts1",
            "remote": "bshare",
            "default_branch": "main",
            "status": "active",
        },
    )

    dashboards = factory_root / "dashboards"
    dashboards.mkdir()
    (dashboards / "decision_inbox_v1.json").write_text(
        json.dumps(
            {"items": [{"project_id": "demo-1", "severity": "BLOCKED", "reason": "GIT_WRITE_LOCK"}]},
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    (dashboards / "decision_inbox_actions_v1.json").write_text(
        json.dumps({"items": [{"project_id": "demo-1", "TEMPLATE_RUN_APPLY": "APPLY_WINDOW=1"}]}, indent=2)
        + "\n",
        encoding="utf-8",
    )

    result = module.main(["--factory-root", str(factory_root)])
    assert result == 0

    md_path = dashboards / "decision_router_v1.md"
    json_path = dashboards / "decision_router_v1.json"
    assert md_path.exists()
    assert json_path.exists()

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["router_version"] == "v1"
    assert len(payload["items"]) == 1
