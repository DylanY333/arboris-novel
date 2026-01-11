import json
import subprocess
from pathlib import Path


def _write_registry(factory_root: Path, project_type: str) -> None:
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
                "type": project_type,
            }
        ],
    }
    (factory_root / "registry.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def _run_resolver(factory_root: Path, project_id: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_factory_project_type_resolver_v1.py",
            "--factory-root",
            str(factory_root),
            "--project-id",
            project_id,
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def test_project_type_resolver_accepts_all_types(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    factory_root.mkdir()

    for project_type in ("SYSTEM", "PRODUCT", "EXPERIMENT"):
        _write_registry(factory_root, project_type)
        result = _run_resolver(factory_root, "demo")
        assert result.returncode == 0
        assert f"PROJECT_TYPE={project_type}" in result.stdout
        assert "REASON_CODE=OK" in result.stdout


def test_project_type_resolver_reports_invalid(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    _write_registry(factory_root, "UNKNOWN_TYPE")

    result = _run_resolver(factory_root, "demo")
    assert result.returncode == 1
    assert "PROJECT_TYPE=UNKNOWN" in result.stdout
    assert "REASON_CODE=PROJECT_TYPE_INVALID" in result.stdout
