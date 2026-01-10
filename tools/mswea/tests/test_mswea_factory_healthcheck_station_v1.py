import importlib.util
import json
import sys
from pathlib import Path


def _write_registry(factory_root: Path, station_root: Path) -> None:
    payload = {
        "factory_root": str(factory_root),
        "projects": [
            {
                "project_id": "demo",
                "repo_root": str(factory_root / "repo"),
                "git_station_root": str(station_root),
                "artifacts_root": str(factory_root / "artifacts/demo"),
                "remote": "bshare",
                "default_branch": "main",
                "status": "active",
                "stations": [
                    {
                        "station_id": "station-1",
                        "git_station_root": str(station_root),
                        "remote": "bshare",
                        "default_branch": "main",
                        "status": "active",
                    }
                ],
            }
        ],
    }
    (factory_root / "registry.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def test_healthcheck_station_markers(tmp_path: Path, monkeypatch, capsys) -> None:
    path = Path("scripts/tools/mswea_factory_healthcheck_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_healthcheck_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)

    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    station_root = tmp_path / "station"
    (station_root / ".git").mkdir(parents=True)
    repo_root = factory_root / "repo"
    repo_root.mkdir()

    _write_registry(factory_root, station_root)

    monkeypatch.setattr(module, "_run_guard", lambda _root: (True, "OK"))
    monkeypatch.setattr(module, "_run_local_exec", lambda *_args: (True, "OK"))

    result = module.main(["--factory-root", str(factory_root)])
    output = capsys.readouterr().out
    assert result == 0
    assert "STATIONS_TOTAL=1" in output
    assert "STATIONS_READY=1" in output
    assert "STATIONS_BLOCKED=0" in output
