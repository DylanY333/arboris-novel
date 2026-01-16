import importlib.util
import os
import stat
import sys

from tools.mswea.mswea_core.runner import runner_executor_v2
from tools.mswea.mswea_core.runner.preflight_v1 import run_preflight


def _write_guard(path, content):
    path.write_text(content, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IEXEC)


def _load_runner_cli():
    repo_root = os.path.abspath(os.getcwd())
    script_path = os.path.join(repo_root, "scripts", "tools", "mswea_runner_v2.py")
    spec = importlib.util.spec_from_file_location("mswea_runner_v2", script_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_preflight_blocks_when_git_missing(tmp_path):
    result = run_preflight(str(tmp_path))
    assert result["ok"] is False
    assert "BLOCKED_BY_ENV_DRIFT" in result["blockers"]


def test_preflight_toolchain_checks_recorded():
    result = run_preflight(os.getcwd())
    toolchain = result["checks"]["toolchain"]
    assert toolchain["python3"] is True
    assert toolchain["search_tool"] in ("rg", "grep")


def test_preflight_exposes_pytest_cmd():
    result = run_preflight(os.getcwd())
    assert "-o addopts=" in result["pytest_cmd"]


def test_runner_blocks_and_skips_guard_on_preflight(monkeypatch, tmp_path, capsys):
    guard = tmp_path / "guard.sh"
    marker = tmp_path / "guard_ran.txt"
    _write_guard(guard, f"#!/usr/bin/env bash\necho ran > {marker}\n")

    def _blocked_preflight(_repo_root):
        return {
            "ok": False,
            "blockers": ["BLOCKED_BY_ENV_DRIFT"],
            "next_steps": ["run in writable terminal / adjust sandbox/EDR permissions"],
            "checks": {"git_lock": {"ok": False}},
            "pytest_cmd": "python3 -m pytest -q -o addopts=",
        }

    monkeypatch.setattr(runner_executor_v2, "run_preflight", _blocked_preflight)
    result = runner_executor_v2.run_guard(None, str(guard), str(tmp_path))

    assert result["state"] == "BLOCKED"
    assert not marker.exists()
    assert os.path.isfile(os.path.join(result["artifact_dir"], "evidence.stdout"))
    assert os.path.isfile(os.path.join(result["artifact_dir"], "status.json"))
    assert os.path.isfile(os.path.join(result["artifact_dir"], "handoff.json"))
    assert os.path.isfile(os.path.join(result["artifact_dir"], "changes.cached.patch"))

    runner_cli = _load_runner_cli()
    monkeypatch.setattr(sys, "argv", ["mswea_runner_v2.py", "--guard-path", str(guard)])
    exit_code = runner_cli.main()
    stdout = capsys.readouterr().out
    assert "RUNNER_PREFLIGHT=BLOCKED" in stdout
    assert "BLOCKED_BY_ENV_DRIFT=1" in stdout
    assert exit_code == 1
