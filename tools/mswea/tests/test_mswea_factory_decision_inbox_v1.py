import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_decision_inbox_v1.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_decision_inbox_v1", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _write_registry(factory_root: Path, projects: list) -> None:
    payload = {"factory_root": str(factory_root), "projects": projects}
    (factory_root / "registry.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def test_decision_inbox_outputs(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    artifacts_one = factory_root / "artifacts" / "demo-1"
    artifacts_two = factory_root / "artifacts" / "demo-2"
    _write_registry(
        factory_root,
        [
            {
                "project_id": "demo-1",
                "repo_root": "/tmp/repo1",
                "git_station_root": "/tmp/station1",
                "artifacts_root": str(artifacts_one),
                "remote": "bshare",
                "default_branch": "main",
                "status": "active",
            },
            {
                "project_id": "demo-2",
                "repo_root": "/tmp/repo2",
                "git_station_root": "/tmp/station2",
                "artifacts_root": str(artifacts_two),
                "remote": "bshare",
                "default_branch": "main",
                "status": "active",
            },
        ],
    )

    dashboards = factory_root / "dashboards"
    dashboards.mkdir(parents=True)
    (dashboards / "factory_status_v1.md").write_text(
        "\n".join(
            [
                "# Factory Status v1",
                "",
                "Project        Status     Reason",
                "demo-1         BLOCKED    GOV_PREFLIGHT_FAIL",
                "demo-2         READY      OK",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    failed_dir = artifacts_two / "mswea" / "local_exec" / "failed"
    failed_dir.mkdir(parents=True)
    (failed_dir / "job.json").write_text("fail", encoding="utf-8")

    result = module.main(["--factory-root", str(factory_root)])
    assert result == 0

    md_path = dashboards / "decision_inbox_v1.md"
    json_path = dashboards / "decision_inbox_v1.json"
    assert md_path.exists()
    assert json_path.exists()

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["decisions_total"] == 2
    assert payload["decisions_blocked"] == 1
    assert payload["decisions_fail"] == 1
