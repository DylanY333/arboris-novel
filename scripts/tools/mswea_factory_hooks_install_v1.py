#!/usr/bin/env python3
"""Install repo-tracked git hook templates into a target .git/hooks directory."""
from __future__ import annotations

import argparse
import stat
from pathlib import Path


HOOK_NAMES = [
    "pre-commit",
    "pre-push",
]


def _resolve_repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _resolve_git_dir(repo_root: Path) -> Path:
    git_path = repo_root / ".git"
    if not git_path.exists():
        raise SystemExit(f".git not found at {git_path}")
    if git_path.is_dir():
        return git_path
    content = git_path.read_text(encoding="utf-8").strip()
    if not content.startswith("gitdir:"):
        raise SystemExit(f"Unsupported .git file format at {git_path}")
    gitdir_value = content.split(":", 1)[1].strip()
    git_dir = (repo_root / gitdir_value).resolve()
    if not git_dir.exists():
        raise SystemExit(f"Resolved gitdir does not exist: {git_dir}")
    return git_dir


def _ensure_exec(path: Path) -> None:
    mode = path.stat().st_mode
    exec_bits = stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH
    if (mode & exec_bits) != exec_bits:
        path.chmod(mode | exec_bits)


def _install_hook(template_path: Path, hooks_dir: Path) -> bool:
    target_path = hooks_dir / template_path.name
    template_bytes = template_path.read_bytes()
    wrote = False
    if target_path.exists():
        if target_path.read_bytes() != template_bytes:
            target_path.write_bytes(template_bytes)
            wrote = True
    else:
        target_path.write_bytes(template_bytes)
        wrote = True
    _ensure_exec(target_path)
    return wrote


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo-root",
        default=None,
        help="Target repo root to install hooks into (defaults to this repo)",
    )
    args = parser.parse_args()

    script_repo_root = _resolve_repo_root()
    target_repo_root = Path(args.repo_root).resolve() if args.repo_root else script_repo_root
    templates_dir = (
        script_repo_root / "scripts" / "tools" / "mswea_factory_hooks_templates_v1"
    )
    if not templates_dir.is_dir():
        raise SystemExit(f"Templates directory missing: {templates_dir}")

    git_dir = _resolve_git_dir(target_repo_root)
    hooks_dir = git_dir / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)

    changed = []
    for hook_name in HOOK_NAMES:
        template_path = templates_dir / hook_name
        if not template_path.is_file():
            raise SystemExit(f"Template missing: {template_path}")
        if _install_hook(template_path, hooks_dir):
            changed.append(hook_name)

    if changed:
        print(f"Installed hooks: {', '.join(changed)}")
    else:
        print("Hooks already up to date")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
