import subprocess


def _run_guard(project_type: str, apply_window: str, approval: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [
            "python3",
            "scripts/tools/mswea_factory_system_project_guard_v1.py",
            "--project-id",
            "demo",
            "--project-type",
            project_type,
            "--apply-window-status",
            apply_window,
            "--approval-status",
            approval,
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def test_system_project_guard_allows_only_when_open_and_approved() -> None:
    allowed = _run_guard("SYSTEM", "OPEN", "APPROVED")
    assert allowed.returncode == 0
    assert "DECISION=ALLOW" in allowed.stdout

    denied = _run_guard("SYSTEM", "CLOSED", "APPROVED")
    assert denied.returncode == 1
    assert "DECISION=DENY" in denied.stdout


def test_system_project_guard_allows_non_system() -> None:
    result = _run_guard("PRODUCT", "CLOSED", "MISSING")
    assert result.returncode == 0
    assert "DECISION=ALLOW" in result.stdout
