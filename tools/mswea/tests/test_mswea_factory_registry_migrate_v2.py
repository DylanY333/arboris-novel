import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_registry_migrate_v2.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_registry_migrate_v2", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_registry_migrate_v2(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    registry_path = factory_root / "registry.json"
    registry_path.write_text(
        json.dumps(
            {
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
                    }
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    result = module.main(["--factory-root", str(factory_root)])
    assert result == 0

    migrated = json.loads(registry_path.read_text(encoding="utf-8"))
    stations = migrated["projects"][0]["stations"]
    assert stations[0]["station_id"] == "default"
    assert stations[0]["git_station_root"] == "/tmp/station"
