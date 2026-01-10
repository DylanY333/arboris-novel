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


def _write_registry(factory_root: Path) -> None:
    payload = {
        "factory_root": str(factory_root),
        "projects": [
            {
                "project_id": "demo",
                "repo_root": str(factory_root / "repo"),
                "git_station_root": "/tmp/station",
                "artifacts_root": str(factory_root / "artifacts/demo"),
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


def test_daemon_respects_station_plan(tmp_path: Path, monkeypatch) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    dashboards = factory_root / "dashboards"
    dashboards.mkdir()

    _write_registry(factory_root)
    plan_path = dashboards / "station_plan_v1.json"
    plan_path.write_text(
        json.dumps(
            {
                "planned_station_keys": ["demo:station-a"],
                "stations": [],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    calls = []

    def _fake_run_local_exec(*_args, **_kwargs):
        calls.append("run")
        return ("OK", "local_exec_ok")

    monkeypatch.setattr(module, "_run_local_exec", _fake_run_local_exec)
    monkeypatch.setattr(module, "_run_healthcheck", lambda *_args: ("OK", "ok"))
    monkeypatch.setattr(module, "_run_weekly_report", lambda *_args: ("SKIP", "missing"))

    result = module.main(["--factory-root", str(factory_root)])
    assert result == 0
    assert len(calls) == 1
