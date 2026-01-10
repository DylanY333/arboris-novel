import importlib.util
import json
import sys
from pathlib import Path


def _load_module():
    path = Path("scripts/tools/mswea_factory_dashboard_v2.py")
    spec = importlib.util.spec_from_file_location("mswea_factory_dashboard_v2", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def _write_registry(path: Path, projects: list) -> None:
    payload = {"factory_root": str(path.parent), "projects": projects}
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_dashboard_v2_outputs(tmp_path: Path) -> None:
    module = _load_module()
    factory_root = tmp_path / "factory"
    dashboards = factory_root / "dashboards"
    dashboards.mkdir(parents=True)

    repo_root = tmp_path / "repo"
    roadmap_path = repo_root / "docs" / "mswea" / "roadmap" / "roadmap_v1.json"
    roadmap_path.parent.mkdir(parents=True, exist_ok=True)
    roadmap_path.write_text(
        json.dumps(
            {
                "tasks": [
                    {"task_id": "TASK-1", "depends_on": ["TASK-0"]},
                    {"task_id": "TASK-0", "depends_on": []},
                ]
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    artifacts_root = factory_root / "artifacts" / "novel-system"
    snapshot_path = artifacts_root / "mswea" / "roadmap" / "snapshot_v1.json"
    snapshot_path.parent.mkdir(parents=True, exist_ok=True)
    snapshot_path.write_text(
        json.dumps(
            {
                "ready_tasks": ["TASK-2", "TASK-3"],
                "tasks": [
                    {"task_id": "TASK-0", "status": "PLANNED"},
                    {"task_id": "TASK-1", "status": "PLANNED"},
                ],
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    weekly_path = artifacts_root / "mswea" / "weekly" / "weekly_report_v1.md"
    weekly_path.parent.mkdir(parents=True, exist_ok=True)
    weekly_path.write_text("# Weekly\n", encoding="utf-8")

    audit_path = artifacts_root / "mswea" / "local_exec" / "audit_v1.jsonl"
    audit_path.parent.mkdir(parents=True, exist_ok=True)
    audit_path.write_text(
        "\n".join(
            [
                json.dumps({"event_type": "RUN_STARTED", "result": "PASS", "task_id": "TASK-0"}),
                json.dumps({"event_type": "RUN_FINISHED", "result": "PASS", "task_id": "TASK-0"}),
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    factory_status = dashboards / "factory_status_v1.md"
    factory_status.write_text(
        "\n".join(
            [
                "# Factory Status v1",
                "",
                "Project        Status     Reason",
                "novel-system   READY      OK",
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    registry_path = factory_root / "registry.json"
    _write_registry(
        registry_path,
        [
            {
                "project_id": "novel-system",
                "repo_root": str(repo_root),
                "git_station_root": "/tmp/station",
                "artifacts_root": str(artifacts_root),
                "remote": "bshare",
                "default_branch": "main",
                "status": "active",
            }
        ],
    )

    result = module.main(["--factory-root", str(factory_root)])
    assert result == 0

    md_path = dashboards / "factory_dashboard_v2.md"
    json_path = dashboards / "factory_dashboard_v2.json"
    assert md_path.exists()
    assert json_path.exists()

    md_text = md_path.read_text(encoding="utf-8")
    assert "Factory Dashboard v2" in md_text
    assert "Next READY Top 5" in md_text
    assert "BLOCKED" in md_text

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["schema_version"] == "factory_dashboard_v2"
    assert payload["summary"][0]["project_id"] == "novel-system"
    assert payload["summary"][0]["status"] == "READY"
    assert payload["summary"][0]["blocked_count"] == 1
