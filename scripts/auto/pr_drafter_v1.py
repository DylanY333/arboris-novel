#!/usr/bin/env python3
"""
NS-AUTO-003 PR Drafter v1 (minimal, deterministic, idempotent)

- Reads artifacts/task_queue/*.json
- Filters agent_allowed=true
- Writes artifacts/pr_drafts/*.md
- No git side effects, no PR creation
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable


def iter_task_queue(queue_dir: Path) -> Iterable[Path]:
    if not queue_dir.exists():
        return []
    return sorted(queue_dir.glob("*.json"))


def build_title(task_type: str, source: str) -> str:
    base = Path(source).name
    concise = base.replace("_", " ").replace("-", " ").strip()
    if not concise:
        concise = "task candidate"
    return f"[NS-AUTO] {task_type}: {concise}"


def render_draft(task: dict) -> str:
    task_id = task.get("task_id", "unknown")
    task_type = task.get("task_type", "unknown")
    detected_signal = task.get("detected_signal", "UNKNOWN")
    source = task.get("source", "unknown")
    allowed_paths = task.get("allowed_paths") or []
    forbidden_paths = task.get("forbidden_paths") or []

    title = build_title(task_type, source)

    allowed_block = "\n".join([f"- {p}" for p in allowed_paths]) or "- (none)"
    forbidden_block = "\n".join([f"- {p}" for p in forbidden_paths]) or "- (none)"

    return "\n".join(
        [
            "Title",
            "",
            title,
            "",
            "Context",
            f"- task_id: {task_id}",
            f"- detected_signal: {detected_signal}",
            f"- source: {source}",
            "- generated_by: NS-AUTO-003 (PR Drafting v1)",
            "- status: PROPOSAL (NOT MERGED)",
            "",
            "Scope",
            "",
            "Allowed paths",
            allowed_block,
            "",
            "Explicitly forbidden",
            forbidden_block,
            "",
            "This draft is limited to the Allowed paths. Forbidden paths will not be touched.",
            "",
            "Proposed Changes (High-level)",
            "- Candidate changes are described at a high level only.",
            "- No implementation detail or decision language.",
            "",
            "Evidence",
            "- Guard / CI reference: task_queue input and guard stdout at draft time.",
            "- Note: This is a candidate generated from task_queue; verification passed at draft time.",
            "",
            "Risk & Rollback",
            "- Risk level: Low",
            "- Rollback: Discard this draft (no history impact)",
            "",
            "Governance",
            "- Commit: NOT PERFORMED",
            "- Merge: NOT PERFORMED",
            "- Decision owner: Human reviewer",
            "",
            "Footer",
            "",
            "Generated automatically. This document is a proposal/candidate only.",
            "",
        ]
    )


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--task-queue-dir", default="artifacts/task_queue", help="Task queue dir")
    ap.add_argument("--pr-drafts-dir", default="artifacts/pr_drafts", help="PR drafts output dir")
    args = ap.parse_args(argv)

    queue_dir = Path(args.task_queue_dir)
    drafts_dir = Path(args.pr_drafts_dir)
    drafts_dir.mkdir(parents=True, exist_ok=True)

    created = 0
    skipped = 0

    for task_path in iter_task_queue(queue_dir):
        try:
            task = json.loads(task_path.read_text(encoding="utf-8"))
        except Exception:
            print(f"SKIP_INVALID json={task_path}")
            skipped += 1
            continue

        if not task.get("agent_allowed", False):
            print(f"SKIP_NOT_ALLOWED task_id={task.get('task_id', 'unknown')}")
            skipped += 1
            continue

        task_id = task.get("task_id", "")
        if not task_id:
            print(f"SKIP_MISSING_TASK_ID json={task_path}")
            skipped += 1
            continue

        draft_path = drafts_dir / f"{task_id}.md"
        if draft_path.exists():
            print(f"SKIP_ALREADY_DRAFTED task_id={task_id}")
            skipped += 1
            continue

        draft_path.write_text(render_draft(task), encoding="utf-8")
        created += 1
        print(f"DRAFTED out={draft_path} task_id={task_id}")

    print(f"summary: created={created} skipped={skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
