#!/usr/bin/env python3
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Dict, Iterable, Mapping

REQUIRED_SETTINGS: Dict[str, object] = {
    "terminal.integrated.shellIntegration.enabled": False,
    "terminal.integrated.shellIntegration.decorationsEnabled": "none",
    "terminal.integrated.shellIntegration.environmentReporting": False,
    "terminal.integrated.suggest.enabled": False,
    "terminal.integrated.stickyScroll.enabled": False,
    "python.terminal.shellIntegration.enabled": False,
    "python.terminal.activateEnvironment": False,
    "python.terminal.useEnvFile": False,
    "python-envs.terminal.showActivateButton": False,
}


def _read_json(path: Path) -> Dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def _check_settings_file(path: Path) -> str:
    if not path.is_file():
        return "SKIP"
    try:
        payload = _read_json(path)
    except json.JSONDecodeError:
        return "FAIL"
    for key, expected in REQUIRED_SETTINGS.items():
        if payload.get(key) != expected:
            return "FAIL"
    return "PASS"


def _check_settings_files(paths: Iterable[Path]) -> str:
    statuses = []
    for path in paths:
        status = _check_settings_file(path)
        if status != "SKIP":
            statuses.append(status)
    if not statuses:
        return "SKIP"
    if "FAIL" in statuses:
        return "FAIL"
    return "PASS"


def _shell_injected(env: Mapping[str, str]) -> int:
    term_program = env.get("TERM_PROGRAM", "")
    term_lower = term_program.lower()
    if "vscode" in term_lower or "cursor" in term_lower:
        return 1
    for key in env:
        if key.startswith("VSCODE_"):
            return 1
    return 0


def _try_lock(git_dir: Path, name: str) -> bool:
    lock_path = git_dir / name
    if lock_path.exists():
        return False
    try:
        fd = os.open(str(lock_path), os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        os.close(fd)
        lock_path.unlink()
        return True
    except OSError:
        if lock_path.exists():
            try:
                lock_path.unlink()
            except OSError:
                pass
        return False


def _check_git_lock_writable(git_dir: Path) -> bool:
    if not git_dir.is_dir():
        return False
    index_ok = _try_lock(git_dir, "index.lock")
    orig_ok = _try_lock(git_dir, "ORIG_HEAD.lock")
    return index_ok and orig_ok


def _resolve_git_station_root(env: Mapping[str, str]) -> Path:
    root_override = env.get("GIT_STATION_ROOT")
    if root_override:
        return Path(root_override).expanduser().resolve(strict=False)
    home_root = env.get("HOME", str(Path.home()))
    return (
        Path(home_root)
        .expanduser()
        .resolve(strict=False)
        / "Dev"
        / "GitStation"
        / "arboris-novel-gitstation"
    )


def main() -> int:
    workspace_settings = Path(".vscode/settings.json")
    user_settings_paths = [
        Path("~/Library/Application Support/Code/User/settings.json").expanduser(),
        Path("~/Library/Application Support/Cursor/User/settings.json").expanduser(),
    ]

    workspace_status = _check_settings_file(workspace_settings)
    user_status = _check_settings_files(user_settings_paths)
    shell_injected = _shell_injected(os.environ)

    repo_git_dir = Path.cwd() / ".git"
    git_write_ok = _check_git_lock_writable(repo_git_dir)

    station_root = _resolve_git_station_root(os.environ)
    station_git_dir = station_root / ".git"
    if station_root.is_dir() and station_git_dir.is_dir():
        station_ok = _check_git_lock_writable(station_git_dir)
    else:
        station_ok = False

    settings_ok = workspace_status != "FAIL" and user_status != "FAIL"
    overall_ok = settings_ok and shell_injected == 0 and git_write_ok and station_ok

    print(f"VSCODE_SETTINGS_WORKSPACE={workspace_status}")
    print(f"VSCODE_SETTINGS_USER={user_status}")
    print(f"SHELL_INJECTED={shell_injected}")
    print(f"GIT_WRITE_LOCK_OK={1 if git_write_ok else 0}")
    print(f"GIT_STATION_ROOT={station_root}")
    print(f"GIT_STATION_OK={1 if station_ok else 0}")
    print(f"MSWEA_DOCTOR_OVERALL={'PASS' if overall_ok else 'FAIL'}")

    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
