import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_apply_window_v2.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_apply_window_v2", path)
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
                    }
                ],
            }
        ],
    }
    (factory_root / "registry.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def test_apply_window_v2_blocks_and_ready(tmp_path: Path, monkeypatch) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    _write_registry(factory_root)

    monkeypatch.delenv("APPLY_WINDOW", raising=False)
    result = module.main(
        [
            "--factory-root",
            str(factory_root),
            "--project-id",
            "demo",
            "--station-allowlist",
            "station-a",
        ]
    )
    assert result == 0
    plan_path = factory_root / "dashboards" / "apply_window_plan_v2.json"
    assert plan_path.exists()
    payload = json.loads(plan_path.read_text(encoding="utf-8"))
    assert payload["status"] == "BLOCKED"

    monkeypatch.setenv("APPLY_WINDOW", "1")
    result = module.main(
        [
            "--factory-root",
            str(factory_root),
            "--project-id",
            "demo",
            "--station-allowlist",
            "station-a",
        ]
    )
    assert result == 0
    payload = json.loads(plan_path.read_text(encoding="utf-8"))
    assert payload["status"] == "READY"

    audit_path = factory_root / "dashboards" / "apply_window_audit_v2.jsonl"
    assert audit_path.exists()
    audit_text = audit_path.read_text(encoding="utf-8")
    assert "station-a" in audit_text
