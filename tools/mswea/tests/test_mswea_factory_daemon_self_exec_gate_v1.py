import json
import subprocess
from pathlib import Path


def _write_registry(factory_root: Path, repo_root: Path, station_root: Path) -> None:
    payload = {
        "factory_root": str(factory_root),
        "projects": [
            {
                "project_id": "demo",
                "repo_root": str(repo_root),
                "git_station_root": str(station_root),
                "artifacts_root": str(factory_root / "artifacts" / "demo"),
                "remote": "bshare",
                "default_branch": "main",
                "status": "active",
                "type": "SYSTEM",
            }
        ],
    }
    (factory_root / "registry.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def _write_apply_window(factory_root: Path, station_root: Path) -> None:
    dashboards = factory_root / "dashboards"
    dashboards.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": "apply_window_plan_v2",
        "generated_at": "2025-01-01T00:00:00Z",
        "project_id": "demo",
        "apply_window": "1",
        "station_allowlist": [],
        "stations_targeted": [{"station_id": "default", "git_station_root": str(station_root)}],
        "status": "READY",
        "reason": "test",
    }
    (dashboards / "apply_window_plan_v2.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def _write_approval(factory_root: Path) -> None:
    approvals = factory_root / "dashboards" / "approvals"
    approvals.mkdir(parents=True, exist_ok=True)
    payload = {"approval_id": "demo", "approve": True, "status": "APPROVED"}
    (approvals / "demo.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )


def _write_repo_stubs(repo_root: Path) -> None:
    scripts_dir = repo_root / "scripts" / "tools"
    scripts_dir.mkdir(parents=True, exist_ok=True)
    healthcheck = scripts_dir / "mswea_factory_healthcheck_v1.py"
    healthcheck.write_text(
        "#!/usr/bin/env python3\nprint('HEALTHCHECK=OK')\n",
        encoding="utf-8",
    )
    local_exec = scripts_dir / "mswea_local_exec_v1.py"
    local_exec.write_text(
        "#!/usr/bin/env python3\nprint('LOCAL_EXEC=OK')\n",
        encoding="utf-8",
    )


def test_daemon_self_exec_gate_allows_when_all_gates_ok(tmp_path: Path) -> None:
    factory_root = tmp_path / "factory"
    factory_root.mkdir()
    repo_root = tmp_path / "repo"
    repo_root.mkdir()
    station_root = tmp_path / "station"
    station_root.mkdir()

    _write_registry(factory_root, repo_root, station_root)
    _write_apply_window(factory_root, station_root)
    _write_approval(factory_root)
    _write_repo_stubs(repo_root)

    result = subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_factory_daemon_v1.py",
            "--factory-root",
            str(factory_root),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0

    log_path = factory_root / "dashboards" / "daemon_log_v1.jsonl"
    assert log_path.exists()
    payload = json.loads(log_path.read_text(encoding="utf-8").splitlines()[-1])
    assert payload["self_exec_gate"]["system_guard"] == "ALLOW"
    assert payload["self_exec_gate"]["exec_allowed"] == "1"
