import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_station_pool_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_station_pool_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _write_registry(factory_root: Path) -> None:
    payload = {
        "factory_root": str(factory_root),
        "projects": [
            {
                "project_id": "demo",
                "repo_root": "/tmp/repo",
                "git_station_root": "/tmp/station",
                "artifacts_root": "/tmp/artifacts",
                "remote": "bshare",
                "default_branch": "main",
                "status": "active",
                "stations": [
                    {
                        "station_id": "station-a",
                        "git_station_root": "/tmp/station-a",
                        "remote": "bshare",
                        "default_branch": "main",
                        "status": "active",
                    },
                    {
                        "station_id": "station-b",
                        "git_station_root": "/tmp/station-b",
                        "remote": "bshare",
                        "default_branch": "main",
                        "status": "active",
                    },
                ],
            }
        ],
    }
    (factory_root / "registry.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def test_station_pool_planner(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    _write_registry(factory_root)

    result = module.main(["--factory-root", str(factory_root)])
    assert result == 0

    plan_path = factory_root / "dashboards" / "station_plan_v1.json"
    assert plan_path.exists()
    payload = json.loads(plan_path.read_text(encoding="utf-8"))
    assert payload["stations_total"] == 2
    assert payload["stations_planned"] == 1
