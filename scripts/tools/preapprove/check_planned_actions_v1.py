#!/usr/bin/env python3
"""Check planned shell actions against pre-approve SSOT (fail-closed)."""
from __future__ import annotations

import argparse
import re
import shlex
from fnmatch import fnmatch
from pathlib import Path
from typing import Dict, List, Tuple


class CheckerError(Exception):
    """Raised when checker preconditions fail."""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check planned shell actions against SSOT")
    parser.add_argument("--ssot", required=True, type=Path, help="Path to SSOT markdown")
    parser.add_argument("--planned", required=True, type=Path, help="Path to planned_actions.txt")
    return parser.parse_args()


def load_ssot(ssot_path: Path) -> Dict[str, List[str]]:
    text = ssot_path.read_text(encoding="utf-8")
    sections = {
        "allowed_write_paths": [],
        "forbidden_paths": [],
        "allowed_command_patterns": [],
        "forbidden_commands": [],
    }
    current = None
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith("## "):
            header = line[3:].strip().lower()
            if header.startswith("allowed write paths"):
                current = "allowed_write_paths"
            elif header.startswith("forbidden paths"):
                current = "forbidden_paths"
            elif header.startswith("allowed command patterns"):
                current = "allowed_command_patterns"
            elif header.startswith("explicitly forbidden commands"):
                current = "forbidden_commands"
            else:
                current = None
            continue
        if current and line.startswith("-"):
            sections[current].append(line.lstrip("- ").strip())

    if any(not sections[key] for key in sections):
        raise CheckerError("ssot_incomplete")
    return sections


def normalize_patterns(patterns: List[str], root: Path) -> List[str]:
    normalized: List[str] = []
    for pattern in patterns:
        if pattern.startswith("~"):
            normalized.append(str(Path(pattern).expanduser()))
        elif pattern.startswith("/"):
            normalized.append(pattern)
        else:
            normalized.append(pattern)
            normalized.append(str(root / pattern))
    return normalized


def path_has_forbidden_keyword(path_str: str) -> bool:
    lowered = path_str.lower()
    return any(keyword in lowered for keyword in ("token", "bearer", "authorization"))


def is_forbidden_path(path_str: str, forbidden_patterns: List[str]) -> bool:
    if path_has_forbidden_keyword(path_str):
        return True
    for pattern in forbidden_patterns:
        if fnmatch(path_str, pattern):
            return True
    return False


def is_allowed_path(path_str: str, allowed_patterns: List[str], forbidden_patterns: List[str]) -> bool:
    if is_forbidden_path(path_str, forbidden_patterns):
        return False
    for pattern in allowed_patterns:
        if fnmatch(path_str, pattern):
            return True
    return False


def extract_redirection_path(line: str) -> str | None:
    match = re.match(r"^cat\s+(?:<<'EOF'\s+)?>(?:\s+)?(\S+)\s*$", line)
    if not match:
        return None
    return match.group(1)


def check_command(line: str, allowed_patterns: List[str], forbidden_patterns: List[str]) -> Tuple[bool, str]:
    stripped = line.strip()
    if not stripped:
        return True, "skip_empty"

    try:
        tokens = shlex.split(stripped)
    except ValueError:
        return False, "invalid_shell_syntax"

    if not tokens:
        return True, "skip_empty"

    command = tokens[0]
    lowered = stripped.lower()
    if "rm -rf" in lowered:
        return False, "forbidden_command:rm -rf"
    if command in {"curl", "wget"}:
        return False, f"forbidden_command:{command}"
    if command in {"ssh", "scp"}:
        return False, f"forbidden_command:{command}"
    if command == "sudo":
        return False, "forbidden_command:sudo"

    repo_root = Path.cwd()
    allowed = normalize_patterns(allowed_patterns, repo_root)
    forbidden = normalize_patterns(forbidden_patterns, repo_root)

    if command == "cat":
        path = extract_redirection_path(stripped)
        if not path:
            return False, "unsupported_cat_pattern"
        target = str((repo_root / path).resolve()) if not Path(path).is_absolute() else path
        if not is_allowed_path(path, allowed, forbidden) and not is_allowed_path(target, allowed, forbidden):
            return False, f"path_not_allowed:{path}"
        return True, "allow"

    if command == "chmod" and len(tokens) == 3 and tokens[1] == "+x":
        path = tokens[2]
        target = str((repo_root / path).resolve()) if not Path(path).is_absolute() else path
        if not is_allowed_path(path, allowed, forbidden) and not is_allowed_path(target, allowed, forbidden):
            return False, f"path_not_allowed:{path}"
        return True, "allow"

    if command == "bash" and len(tokens) >= 2:
        path = tokens[1]
        if not path.startswith("scripts/guards/") or not path.endswith(".sh"):
            if path == "scripts/dev/wave2_gates.sh" and len(tokens) >= 3:
                gate = tokens[2]
                if gate in {"g0", "g1", "g2", "g3", "all"}:
                    return True, "allow"
            return False, "unsupported_bash_target"
        target = str((repo_root / path).resolve())
        if not is_allowed_path(path, allowed, forbidden) and not is_allowed_path(target, allowed, forbidden):
            return False, f"path_not_allowed:{path}"
        return True, "allow"

    if command == "codex":
        if len(tokens) >= 2 and tokens[1] == "exec" and "--dry-run" in tokens:
            return True, "allow"
        return False, "forbidden_command:codex_not_dry_run"

    if command == "python3" and len(tokens) >= 2:
        path = tokens[1]
        if not path.startswith("scripts/tools/") or not path.endswith(".py"):
            return False, "unsupported_python_target"
        target = str((repo_root / path).resolve())
        if not is_allowed_path(path, allowed, forbidden) and not is_allowed_path(target, allowed, forbidden):
            return False, f"path_not_allowed:{path}"
        return True, "allow"

    if command == "git" and len(tokens) >= 2:
        sub = tokens[1]
        if sub == "add" and len(tokens) == 3:
            path = tokens[2]
            target = str((repo_root / path).resolve()) if not Path(path).is_absolute() else path
            if not is_allowed_path(path, allowed, forbidden) and not is_allowed_path(target, allowed, forbidden):
                return False, f"path_not_allowed:{path}"
            return True, "allow"
        if sub == "diff" and len(tokens) == 2:
            return True, "allow"
        if sub == "rev-parse" and len(tokens) == 3 and tokens[2] == "--show-toplevel":
            return True, "allow"
        if sub == "status" and len(tokens) == 3 and tokens[2] == "--porcelain":
            return True, "allow"
        if sub == "worktree" and len(tokens) >= 3:
            action = tokens[2]
            if action == "prune" and len(tokens) == 3:
                return True, "allow"
            if action == "add":
                if len(tokens) == 6 and tokens[3] == "--detach" and tokens[5] == "HEAD":
                    path = tokens[4]
                elif len(tokens) == 5 and tokens[4] == "HEAD":
                    path = tokens[3]
                else:
                    return False, "unsupported_git_worktree_add"
                target = str((repo_root / path).resolve()) if not Path(path).is_absolute() else path
                if not is_allowed_path(path, allowed, forbidden) and not is_allowed_path(target, allowed, forbidden):
                    return False, f"path_not_allowed:{path}"
                return True, "allow"
            if action == "remove":
                if len(tokens) == 5 and tokens[3] == "--force":
                    path = tokens[4]
                elif len(tokens) == 4:
                    path = tokens[3]
                else:
                    return False, "unsupported_git_worktree_remove"
                target = str((repo_root / path).resolve()) if not Path(path).is_absolute() else path
                if not is_allowed_path(path, allowed, forbidden) and not is_allowed_path(target, allowed, forbidden):
                    return False, f"path_not_allowed:{path}"
                return True, "allow"
            return False, "unsupported_git_worktree_command"
        if sub == "commit" and len(tokens) >= 4 and tokens[2] == "-m":
            return True, "allow"
        return False, "unsupported_git_command"

    return False, "command_not_allowed"


def main() -> int:
    args = parse_args()
    try:
        policy = load_ssot(args.ssot)
    except Exception as exc:
        print(f"RESULT=FAIL reason={exc}")
        return 1

    planned_lines = args.planned.read_text(encoding="utf-8").splitlines()
    denied: List[str] = []

    for line in planned_lines:
        allowed, reason = check_command(
            line,
            policy["allowed_write_paths"],
            policy["forbidden_paths"],
        )
        if not allowed and line.strip():
            denied.append(f"DENY reason={reason} command={line.strip()}")

    if denied:
        for entry in denied:
            print(entry)
        print("RESULT=FAIL")
        return 1

    print("RESULT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
