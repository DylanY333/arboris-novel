import os
import shutil
import subprocess

PYTEST_CMD = "python3 -m pytest -q -o addopts="


def _add_blocker(blockers, value):
    if value not in blockers:
        blockers.append(value)


def _try_lock(path):
    try:
        with open(path, "x", encoding="utf-8"):
            pass
        os.remove(path)
        return True
    except FileExistsError:
        return False
    except OSError:
        return False


def _check_git_write(repo_root, checks, blockers, next_steps):
    git_dir = os.path.join(repo_root, ".git")
    if not os.path.isdir(git_dir):
        print("GIT_DIR_WRITABLE=0")
        print("GIT_INDEX_LOCK_WRITABLE=0")
        print("GIT_ORIG_HEAD_LOCK_WRITABLE=0")
        _add_blocker(blockers, "BLOCKED_BY_GIT_WRITE")
        _add_blocker(blockers, "BLOCKED_BY_ENV_DRIFT")
        print("BLOCKED_BY_GIT_WRITE=1")
        print("BLOCKED_BY_ENV_DRIFT=1")
        print("NEXT_STEP=run_git_write_fix_pack_v1")
        checks["git_write"] = {"ok": False, "detail": "missing .git"}
        next_steps.append("run_git_write_fix_pack_v1")
        return

    dir_writable = 1 if os.access(git_dir, os.W_OK) else 0
    index_writable = 1 if _try_lock(os.path.join(git_dir, "index.lock")) else 0
    orig_writable = 1 if _try_lock(os.path.join(git_dir, "ORIG_HEAD.lock")) else 0

    print(f"GIT_DIR_WRITABLE={dir_writable}")
    print(f"GIT_INDEX_LOCK_WRITABLE={index_writable}")
    print(f"GIT_ORIG_HEAD_LOCK_WRITABLE={orig_writable}")

    checks["git_write"] = {
        "ok": bool(dir_writable and index_writable and orig_writable),
        "dir_writable": bool(dir_writable),
        "index_lock_writable": bool(index_writable),
        "orig_head_lock_writable": bool(orig_writable),
    }

    if not (dir_writable and index_writable and orig_writable):
        _add_blocker(blockers, "BLOCKED_BY_GIT_WRITE")
        _add_blocker(blockers, "BLOCKED_BY_ENV_DRIFT")
        print("BLOCKED_BY_GIT_WRITE=1")
        print("BLOCKED_BY_ENV_DRIFT=1")
        print("NEXT_STEP=run_git_write_fix_pack_v1")
        next_steps.append("run_git_write_fix_pack_v1")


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

    _check_git_write(repo_root, checks, blockers, next_steps)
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
