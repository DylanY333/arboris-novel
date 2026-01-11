import json
import subprocess
from pathlib import Path


def test_system_dashboard_outputs_files(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    registry = {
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
                "type": "SYSTEM",
            }
        ],
    }
    (factory_root / "registry.json").write_text(
        json.dumps(registry, indent=2) + "\n", encoding="utf-8"
    )
    dashboards = factory_root / "dashboards"
    dashboards.mkdir(parents=True, exist_ok=True)
    (dashboards / "apply_window_plan_v2.json").write_text(
        json.dumps({"apply_window": "1", "status": "READY"}, indent=2) + "\n",
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_factory_system_dashboard_v1.py",
            "--factory-root",
            str(factory_root),
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0
    assert (dashboards / "factory_system_dashboard_v1.json").exists()
    assert (dashboards / "factory_system_dashboard_v1.md").exists()
