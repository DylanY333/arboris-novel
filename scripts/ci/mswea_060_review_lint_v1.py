#!/usr/bin/env python3
"""MSWEA-060 review lint (non-blocking)."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Iterable, List, Optional


FORBIDDEN_PREFIXES = ("openspec/", "backend/", ".git/")
ARTIFACTS_ALLOWED_PREFIXES = ("artifacts/pr_packages/",)
ARTIFACTS_ALLOWED_FILES = ("artifacts/task_done/",)


def _run_git(args: List[str]) -> str:
    return subprocess.check_output(args, text=True, stderr=subprocess.STDOUT).strip()


def _get_changed_files(base: Optional[str], head: Optional[str]) -> List[str]:
    if not base or not head:
        return []
    try:
        out = _run_git(["git", "diff", "--name-only", f"{base}..{head}"])
        return [line for line in out.splitlines() if line.strip()]
    except Exception:
        return []


def _load_pr_body_from_event(event_path: Optional[str]) -> Optional[str]:
    if not event_path:
        return None
    try:
        data = json.loads(Path(event_path).read_text(encoding="utf-8"))
        body = data.get("pull_request", {}).get("body")
        if isinstance(body, str) and body.strip():
            return body
    except Exception:
        return None
    return None


def _find_pr_package_body() -> Optional[str]:
    root = Path.cwd()
    candidates = list(root.glob("artifacts/pr_packages/**/PR_BODY.md"))
    if not candidates:
        return None
    return candidates[0].read_text(encoding="utf-8")


def _check_pr_body_sections(body: str) -> bool:
    required = ["Title", "Context", "Scope", "Evidence", "Risk", "Governance"]
    return all(section in body for section in required)


def _check_evidence_command(body: str) -> bool:
    return "./scripts/guards/" in body


def _print(msg: str) -> None:
    print(msg)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default=None)
    ap.add_argument("--head", default=None)
    args = ap.parse_args()

    base = args.base
    head = args.head

    changed = _get_changed_files(base, head)
    no_diff = not changed
    if no_diff:
        _print("NOTICE: NO_DIFF_AVAILABLE")

    for path in changed:
        if path.startswith(FORBIDDEN_PREFIXES):
            _print(f"WARNING: FORBIDDEN_PATH_TOUCHED path={path}")

    for path in changed:
        if path.startswith("artifacts/"):
            allowed = path.startswith(ARTIFACTS_ALLOWED_PREFIXES) or path.startswith(
                ARTIFACTS_ALLOWED_FILES
            )
            if not allowed:
                _print(f"WARNING: ARTIFACTS_COMMITTED path={path}")

    pr_body = _load_pr_body_from_event(os.environ.get("GITHUB_EVENT_PATH"))
    if pr_body is None:
        pr_body = _find_pr_package_body()
        if pr_body is None:
            template = Path(".github/pull_request_template.md")
            checklist = Path("docs/mswea/standards/mswea_review_checklist_v1.md")
            if not template.exists() or not checklist.exists():
                _print("NOTICE: PR_BODY_SECTIONS_MISSING")

    if pr_body:
        if not _check_pr_body_sections(pr_body):
            _print("NOTICE: PR_BODY_SECTIONS_MISSING")
        if not _check_evidence_command(pr_body):
            if no_diff:
                _print("INFO: EVIDENCE_COMMAND_MISSING")
                _print("EVIDENCE_SEVERITY_REASON=no_diff")
            else:
                _print("NOTICE: EVIDENCE_COMMAND_MISSING")
                _print("EVIDENCE_SEVERITY_REASON=diff_available")

    _print("RESULT: PASS (non-blocking)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
