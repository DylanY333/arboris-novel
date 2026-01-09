import json
import os
import stat

import pytest

from tools.mswea.mswea_core.runner import runner_executor_v2
from tools.mswea.mswea_core.runner.runner_executor_v2 import run_guard


def _write_guard(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


def _ok_preflight(_repo_root):
    return {"ok": True, "blockers": [], "next_steps": [], "checks": {}, "pytest_cmd": ""}


def _write_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_runner_allows_ready_task(tmp_path, monkeypatch):
    repo_root = tmp_path
    guard = repo_root / "scripts" / "guards" / "mswea_test_ready_001_v1_run_all.sh"
    _write_guard(guard, "#!/usr/bin/env bash\necho ready-guard\n")

    roadmap = {
        "schema_version": "roadmap_v1",
        "modules": [{"module_id": "core", "name": "Core"}],
        "tasks": [
            {"task_id": "MSWEA-TEST-READY-001", "module_id": "core", "title": "Ready"}
        ],
    }
    snapshot = {
        "schema_version": "snapshot_v1",
        "modules": [],
        "tasks": [
            {"task_id": "MSWEA-TEST-READY-001", "module_id": "core", "title": "Ready", "status": "PLANNED"}
        ],
    }
    _write_json(repo_root / "docs" / "mswea" / "roadmap" / "roadmap_v1.json", roadmap)
    _write_json(repo_root / "artifacts" / "mswea" / "roadmap" / "snapshot_v1.json", snapshot)

    monkeypatch.setattr(runner_executor_v2, "run_preflight", _ok_preflight)
    result = run_guard("MSWEA-TEST-READY-001", None, str(repo_root))

    assert result["state"] in {"PASS", "FAIL"}
    evidence_path = os.path.join(result["artifact_dir"], "evidence.stdout")
    assert b"ready-guard" in open(evidence_path, "rb").read()
    assert os.path.isdir(os.path.join(result["artifact_dir"], "policy_pack"))


def test_runner_blocks_locked_task(tmp_path, monkeypatch):
    repo_root = tmp_path
    guard = repo_root / "scripts" / "guards" / "mswea_test_locked_001_v1_run_all.sh"
    _write_guard(guard, "#!/usr/bin/env bash\necho should-not-run\n")

    roadmap = {
        "schema_version": "roadmap_v1",
        "modules": [{"module_id": "core", "name": "Core"}],
        "tasks": [
            {
                "task_id": "MSWEA-TEST-LOCKED-001",
                "module_id": "core",
                "title": "Locked",
                "depends_on": ["MSWEA-DEP-001"],
            },
            {"task_id": "MSWEA-DEP-001", "module_id": "core", "title": "Dep"},
        ],
    }
    snapshot = {
        "schema_version": "snapshot_v1",
        "modules": [],
        "tasks": [
            {"task_id": "MSWEA-TEST-LOCKED-001", "module_id": "core", "title": "Locked", "status": "PLANNED"},
            {"task_id": "MSWEA-DEP-001", "module_id": "core", "title": "Dep", "status": "PLANNED"},
        ],
    }
    _write_json(repo_root / "docs" / "mswea" / "roadmap" / "roadmap_v1.json", roadmap)
    _write_json(repo_root / "artifacts" / "mswea" / "roadmap" / "snapshot_v1.json", snapshot)

    monkeypatch.setattr(runner_executor_v2, "run_preflight", _ok_preflight)
    result = run_guard("MSWEA-TEST-LOCKED-001", None, str(repo_root))

    assert result["state"] == "BLOCKED"
    assert result["exit_code"] == 0
    closeout_md = os.path.join(result["artifact_dir"], "closeout", "closeout.md")
    content = open(closeout_md, "r", encoding="utf-8").read()
    assert "DAG_STATUS=LOCKED" in content
    assert "MISSING_DEPENDENCIES" in content
    assert not os.path.isdir(os.path.join(result["artifact_dir"], "policy_pack"))
