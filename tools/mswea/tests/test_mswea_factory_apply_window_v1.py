import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_apply_window_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_apply_window_v1", path)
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


def test_apply_window_blocked_and_ready(tmp_path: Path, monkeypatch) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    project = {
        "project_id": "demo-project",
        "repo_root": str(tmp_path / "repo"),
        "git_station_root": str(tmp_path / "station"),
        "artifacts_root": str(tmp_path / "artifacts" / "demo"),
        "remote": "bshare",
        "default_branch": "main",
        "status": "active",
    }
    _write_registry(factory_root, project)

    monkeypatch.delenv("APPLY_WINDOW", raising=False)
    result = module.main(
        [
            "--factory-root",
            str(factory_root),
            "--project-id",
            "demo-project",
            "--allowlist",
            "demo-project",
        ]
    )
    assert result == 0
    plan = json.loads(
        (factory_root / "dashboards" / "apply_window_plan_v1.json").read_text(
            encoding="utf-8"
        )
    )
    assert plan["status"] == "BLOCKED"

    monkeypatch.setenv("APPLY_WINDOW", "1")
    result = module.main(
        [
            "--factory-root",
            str(factory_root),
            "--project-id",
            "demo-project",
            "--allowlist",
            "demo-project",
        ]
    )
    assert result == 0
    plan = json.loads(
        (factory_root / "dashboards" / "apply_window_plan_v1.json").read_text(
            encoding="utf-8"
        )
    )
    assert plan["status"] == "READY"
    audit_path = factory_root / "dashboards" / "apply_window_audit_v1.jsonl"
    assert audit_path.exists()
