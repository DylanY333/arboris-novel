import json
import os
import stat

import pytest

from tools.mswea.mswea_core.runner import runner_executor_v2
from tools.mswea.mswea_core.runner.runner_executor_v2 import resolve_guard_path, run_guard


def _write_guard(path, content):
    path.write_text(content, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


def test_requires_exactly_one_selector(tmp_path):
    repo_root = str(tmp_path)
    with pytest.raises(ValueError):
        resolve_guard_path(None, None, repo_root)
    with pytest.raises(ValueError):
        resolve_guard_path("MSWEA-P3-IMPL-001", "scripts/guards/x.sh", repo_root)


def _ok_preflight(_repo_root):
    return {"ok": True, "blockers": [], "next_steps": [], "checks": {}, "pytest_cmd": ""}


def test_executes_guard_and_captures_stdout(tmp_path, monkeypatch):
    repo_root = str(tmp_path)
    guard = tmp_path / "guard.sh"
    _write_guard(guard, "#!/usr/bin/env bash\necho runner-test\n")

    monkeypatch.setattr(runner_executor_v2, "run_preflight", _ok_preflight)
    result = run_guard(None, str(guard), repo_root)

    artifact_dir = result["artifact_dir"]
    evidence_path = os.path.join(artifact_dir, "evidence.stdout")
    status_path = os.path.join(artifact_dir, "status.json")
    handoff_path = os.path.join(artifact_dir, "handoff.json")
    patch_path = os.path.join(artifact_dir, "changes.cached.patch")

    assert os.path.isfile(evidence_path)
    assert os.path.isfile(status_path)
    assert os.path.isfile(handoff_path)
    assert os.path.isfile(patch_path)
    assert b"runner-test" in open(evidence_path, "rb").read()

    status = json.load(open(status_path, "r", encoding="utf-8"))
    for field in ["job_id", "task_id", "state", "exit_code", "started_at", "finished_at"]:
        assert field in status


def test_runner_exit_code_matches_guard(tmp_path, monkeypatch):
    repo_root = str(tmp_path)
    guard = tmp_path / "guard_fail.sh"
    _write_guard(guard, "#!/usr/bin/env bash\nexit 7\n")

    monkeypatch.setattr(runner_executor_v2, "run_preflight", _ok_preflight)
    result = run_guard(None, str(guard), repo_root)
    assert result["exit_code"] == 7
