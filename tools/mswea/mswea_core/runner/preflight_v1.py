import os
import shutil
import subprocess

PYTEST_CMD = "python3 -m pytest -q -o addopts="


def _check_git_lock(repo_root, checks, blockers, next_steps):
    git_dir = os.path.join(repo_root, ".git")
    if not os.path.isdir(git_dir):
        blockers.append("BLOCKED_BY_ENV_DRIFT")
        checks["git_lock"] = {"ok": False, "detail": "missing .git"}
        next_steps.append("run in writable terminal / adjust sandbox/EDR permissions")
        return

    lock_path = os.path.join(git_dir, "index.lock")
    try:
        fd = os.open(lock_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        os.close(fd)
        os.unlink(lock_path)
        checks["git_lock"] = {"ok": True}
    except OSError as exc:
        print("GIT_INDEX_LOCK_WRITABLE=0")
        print("NEXT_STEP=use_git_writable_terminal_context")
        blockers.append("BLOCKED_BY_ENV_DRIFT")
        checks["git_lock"] = {"ok": False, "detail": str(exc)}
        next_steps.append("run in writable terminal / adjust sandbox/EDR permissions")


def _check_git_status(repo_root, checks, blockers, next_steps):
    if shutil.which("git") is None:
        blockers.append("BLOCKED_BY_ENV_DRIFT")
        checks["git_status"] = {"ok": False, "detail": "git not found"}
        next_steps.append("install git or adjust PATH")
        return

    result = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=repo_root,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if result.returncode != 0:
        blockers.append("BLOCKED_BY_ENV_DRIFT")
        checks["git_status"] = {"ok": False, "detail": result.stderr.strip()}
        next_steps.append("ensure git repo is usable")
        return

    if result.stdout.strip():
        blockers.append("BLOCKED_BY_SCOPE_VIOLATION")
        checks["git_status"] = {"ok": False, "detail": "workspace not clean"}
        next_steps.append("clean workspace or stash changes")
        return

    checks["git_status"] = {"ok": True}


def _check_toolchain(checks, blockers, next_steps):
    python_ok = shutil.which("python3") is not None
    bash_ok = shutil.which("bash") is not None
    rg_path = shutil.which("rg")
    grep_path = shutil.which("grep")

    search_tool = "rg" if rg_path else "grep" if grep_path else ""

    checks["toolchain"] = {
        "python3": python_ok,
        "bash": bash_ok,
        "search_tool": search_tool,
    }

    if not python_ok:
        blockers.append("BLOCKED_BY_MISSING_DEP")
        next_steps.append("install python3")
    if not bash_ok:
        blockers.append("BLOCKED_BY_MISSING_DEP")
        next_steps.append("install bash")
    if not search_tool:
        blockers.append("BLOCKED_BY_MISSING_DEP")
        next_steps.append("install rg or grep")


def run_preflight(repo_root):
    checks = {}
    blockers = []
    next_steps = []

    _check_git_lock(repo_root, checks, blockers, next_steps)
    _check_git_status(repo_root, checks, blockers, next_steps)
    _check_toolchain(checks, blockers, next_steps)

    ok = len(blockers) == 0

    return {
        "ok": ok,
        "blockers": blockers,
        "next_steps": next_steps,
        "checks": checks,
        "pytest_cmd": PYTEST_CMD,
    }
