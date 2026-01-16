import json
import os
import stat
import sys

from tools.mswea.mswea_core.runner import evidence_capture_v2
from tools.mswea.mswea_core.runner import runner_executor_v2


def _write_guard(path, content):
    path.write_text(content, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


def test_run_and_capture_combines_stdout_and_stderr(tmp_path):
    cmd = [
        sys.executable,
        "-c",
        "import sys; print('out'); print('err', file=sys.stderr)",
    ]
    capture = evidence_capture_v2.run_and_capture(cmd, str(tmp_path))
    evidence_path = capture["evidence_path"]
    output = open(evidence_path, "rb").read()
    assert b"out" in output
    assert b"err" in output


def test_status_json_contains_capture_fields(monkeypatch, tmp_path):
    guard = tmp_path / "guard.sh"
    _write_guard(guard, "#!/usr/bin/env bash\necho ok\n")

    def _ok_preflight(_repo_root):
        return {"ok": True, "blockers": [], "next_steps": [], "checks": {}, "pytest_cmd": ""}

    monkeypatch.setattr(runner_executor_v2, "run_preflight", _ok_preflight)

    result = runner_executor_v2.run_guard(None, str(guard), str(tmp_path))
    status_path = os.path.join(result["artifact_dir"], "status.json")
    payload = json.load(open(status_path, "r", encoding="utf-8"))

    assert payload["command"] == [str(guard)]
    assert isinstance(payload["duration_ms"], int)
    assert isinstance(payload["capture_bytes"], int)


def test_policy_pack_seed_created(monkeypatch, tmp_path):
    guard = tmp_path / "guard.sh"
    _write_guard(guard, "#!/usr/bin/env bash\necho ok\n")

    def _ok_preflight(_repo_root):
        return {"ok": True, "blockers": [], "next_steps": [], "checks": {}, "pytest_cmd": ""}

    monkeypatch.setattr(runner_executor_v2, "run_preflight", _ok_preflight)

    result = runner_executor_v2.run_guard(None, str(guard), str(tmp_path))
    pack_dir = os.path.join(result["artifact_dir"], "policy_pack")
    assert os.path.isfile(os.path.join(pack_dir, "run_summary.json"))
    assert os.path.isfile(os.path.join(pack_dir, "run_summary.md"))


def test_runner_uses_capture_and_seeds_on_blocked(monkeypatch, tmp_path):
    guard = tmp_path / "guard.sh"
    _write_guard(guard, "#!/usr/bin/env bash\necho ok\n")

    called = {"run_and_capture": False}

    def _ok_preflight(_repo_root):
        return {"ok": True, "blockers": [], "next_steps": [], "checks": {}, "pytest_cmd": ""}

    def _capture(cmd, artifact_dir):
        called["run_and_capture"] = True
        return evidence_capture_v2.run_and_capture(cmd, artifact_dir)

    monkeypatch.setattr(runner_executor_v2, "run_preflight", _ok_preflight)
    monkeypatch.setattr(runner_executor_v2, "run_and_capture", _capture)

    result = runner_executor_v2.run_guard(None, str(guard), str(tmp_path))
    assert called["run_and_capture"] is True
    assert os.path.isdir(os.path.join(result["artifact_dir"], "policy_pack"))

    def _blocked_preflight(_repo_root):
        return {
            "ok": False,
            "blockers": ["BLOCKED_BY_ASSUMPTION_BREAK"],
            "next_steps": ["stop"],
            "checks": {},
            "pytest_cmd": "",
        }

    monkeypatch.setattr(runner_executor_v2, "run_preflight", _blocked_preflight)
    blocked_result = runner_executor_v2.run_guard(None, str(guard), str(tmp_path))
    blocked_pack = os.path.join(blocked_result["artifact_dir"], "policy_pack")
    assert os.path.isfile(os.path.join(blocked_pack, "run_summary.json"))
    assert os.path.isfile(os.path.join(blocked_pack, "run_summary.md"))
