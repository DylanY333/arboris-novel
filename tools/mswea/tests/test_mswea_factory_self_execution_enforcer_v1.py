import subprocess


def _run_enforcer(project_type: str, preflight: str, apply_window: str, approval: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_factory_self_execution_enforcer_v1.py",
            "--project-type",
            project_type,
            "--preflight-ok",
            preflight,
            "--apply-window-ok",
            apply_window,
            "--approval-ok",
            approval,
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def test_self_execution_enforcer_allows_with_all_gates() -> None:
    result = _run_enforcer("SYSTEM", "PASS", "PASS", "PASS")
    assert result.returncode == 0
    assert "EXEC_ALLOWED=1" in result.stdout


def test_self_execution_enforcer_blocks_without_approval() -> None:
    result = _run_enforcer("SYSTEM", "PASS", "PASS", "FAIL")
    assert result.returncode == 1
    assert "EXEC_ALLOWED=0" in result.stdout
