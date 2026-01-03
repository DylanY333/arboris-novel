#!/usr/bin/env python3
"""
NS-AUTO-002 Queue Runner v1 (minimal, deterministic-ish, idempotent)

- Reads artifacts/inbox/**
- Classifies each inbox item into a task candidate using the v1 minimal routing rules
- Writes artifacts/task_queue/*.json (append-only)
- DOES NOT perform any git write ops (no commit/push/merge)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Iterable, Set, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.tools.mswea_040_canonical_key_v1 import compute_canonical_key
from scripts.tools.mswea_040_entry_dedup_v1 import enforce_entry_dedup


MAX_READ_BYTES = 256 * 1024  # 256KB
MAX_READ_LINES = 4000


@dataclass(frozen=True)
class RoutingResult:
    input_type: str
    detected_signal: str
    task_type: str
    agent_allowed: bool
    allowed_paths: list[str]
    forbidden_paths: list[str]


def get_repo_root() -> Path:
    try:
        out = subprocess.check_output(
            ["git", "rev-parse", "--show-toplevel"],
            stderr=subprocess.STDOUT,
            text=True,
        ).strip()
        if out:
            return Path(out)
    except Exception:
        pass
    return Path.cwd()


def sha256_hex(s: str) -> str:
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


def read_text_limited(p: Path) -> str:
    try:
        data = p.read_bytes()[:MAX_READ_BYTES]
        text = data.decode("utf-8", errors="replace")
        lines = text.splitlines()
        if len(lines) > MAX_READ_LINES:
            lines = lines[:MAX_READ_LINES]
        return "\n".join(lines)
    except Exception:
        return ""


def detect_signal(text: str) -> str:
    block_markers = [
        "Governance FAIL",
        "MUST NOT",
        "REPO_LOCK_OR_PERMISSION",
        "Operation not permitted",
        "Permission denied",
    ]
    fail_markers = [
        "FAIL",
        "exit=1",
        "Traceback",
        "AssertionError",
    ]

    for marker in block_markers:
        if marker in text:
            return "BLOCK"
    for marker in fail_markers:
        if marker in text:
            return "FAIL"
    return "WARN"


def classify_input_type(rel_path: str) -> str:
    rp = rel_path.lower()

    if rp.endswith(".patch") or rp.endswith(".diff"):
        return "git_diff"

    if "commit_intent.json" in rp or "triage_report.txt" in rp:
        return "inbox_artifact"
    if rp.startswith("ci_") or "/ci/" in rp or "github" in rp:
        return "ci_stdout"
    if rp.startswith("guard_") or "/guards/" in rp or "stdout" in rp:
        return "ci_stdout"

    return "inbox_artifact"


def infer_task_type_from_text(text: str) -> Tuple[str, bool]:
    if "openspec/" in text:
        return ("spec_only_delta", False)
    if "scripts/guards/" in text:
        return ("impl_guard_only", True)
    if "backend/tests/" in text:
        return ("test_only", True)
    if "backend/" in text:
        return ("impl_code_only", True)
    if "docs/" in text or "README.md" in text:
        return ("doc_only", True)

    return ("doc_only", False)


def paths_matrix(task_type: str) -> Tuple[list[str], list[str], bool]:
    if task_type == "impl_guard_only":
        return (["scripts/guards/**"], ["openspec/**", "backend/**", ".git/**"], True)

    if task_type == "test_only":
        return (["backend/tests/**"], ["openspec/**", "backend/app/**", ".git/**"], True)

    if task_type == "impl_code_only":
        return (["backend/**"], ["openspec/**", "scripts/**", ".git/**"], True)

    if task_type == "doc_only":
        return (["docs/**", "README.md"], ["openspec/**", "backend/**", "scripts/**", ".git/**"], True)

    if task_type == "spec_only_delta":
        return (["openspec/**"], ["backend/**", "scripts/**", ".git/**"], False)

    return (["docs/**"], ["openspec/**", "backend/**", "scripts/**", ".git/**"], False)


def route_one(rel_path: str, text: str) -> RoutingResult:
    input_type = classify_input_type(rel_path)
    signal = detect_signal(text)

    task_type, agent_allowed = infer_task_type_from_text(text)
    allowed, forbidden, agent_allowed_matrix = paths_matrix(task_type)
    agent_allowed = bool(agent_allowed_matrix) and bool(agent_allowed)

    return RoutingResult(
        input_type=input_type,
        detected_signal=signal,
        task_type=task_type,
        agent_allowed=agent_allowed,
        allowed_paths=allowed,
        forbidden_paths=forbidden,
    )


def load_existing_keys(task_queue_dir: Path) -> Set[str]:
    keys: Set[str] = set()
    if not task_queue_dir.exists():
        return keys

    for fp in task_queue_dir.glob("*.json"):
        try:
            data = json.loads(fp.read_text(encoding="utf-8"))
            ck = data.get("canonical_key")
            if isinstance(ck, str) and ck:
                keys.add(ck)
        except Exception:
            continue
    return keys


def build_task_id(canonical_key: str) -> str:
    ts = datetime.now().strftime("%Y%m%d%H%M%S")
    short = sha256_hex(canonical_key)[:8]
    return f"auto-{ts}-{short}"


def write_task(task_queue_dir: Path, task: dict) -> Path:
    task_queue_dir.mkdir(parents=True, exist_ok=True)
    out_path = task_queue_dir / f"{task['task_id']}.json"
    out_path.write_text(json.dumps(task, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return out_path


def iter_inbox_files(inbox_dir: Path) -> Iterable[Path]:
    if not inbox_dir.exists():
        return []
    return sorted([p for p in inbox_dir.rglob("*") if p.is_file()])


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", default=None, help="Override repo root (default: git rev-parse --show-toplevel)")
    ap.add_argument("--inbox-dir", default="artifacts/inbox", help="Inbox directory (relative to repo root)")
    ap.add_argument("--task-queue-dir", default="artifacts/task_queue", help="Task queue output dir (relative to repo root)")
    ap.add_argument("--dry-run", action="store_true", help="Do not write outputs; print what would be done")
    args = ap.parse_args(argv)

    repo_root = Path(args.repo_root) if args.repo_root else get_repo_root()
    inbox_dir = (repo_root / args.inbox_dir).resolve()
    task_queue_dir = (repo_root / args.task_queue_dir).resolve()
    canonical_index_path = (repo_root / "artifacts/canonical_index/index.json").resolve()
    dedup_enabled = os.environ.get("MSWEA_040_DEDUP", "1") != "0"

    print(f"repo_root={repo_root}")
    print(f"inbox_dir={inbox_dir}")
    print(f"task_queue_dir={task_queue_dir}")

    existing_keys = load_existing_keys(task_queue_dir)
    created = 0
    skipped = 0

    for p in iter_inbox_files(inbox_dir):
        rel = str(p.relative_to(repo_root))

        text = read_text_limited(p)
        rr = route_one(rel, text)
        source_rel = f"{args.inbox_dir}/{str(p.relative_to(inbox_dir))}".replace("\\", "/")
        ck = compute_canonical_key(rr.task_type, source_rel, text)
        task_id = build_task_id(ck)

        if dedup_enabled:
            accepted = enforce_entry_dedup(canonical_index_path, ck, rr.task_type, source_rel, task_id)
            if not accepted:
                print(f"REJECT_DUP canonical_key={ck} source={source_rel}")
                skipped += 1
                continue
            print(f"ACCEPT canonical_key={ck} source={source_rel}")

        if ck in existing_keys:
            print(f"SKIP_ALREADY_QUEUED canonical_key={ck}")
            skipped += 1
            continue

        task = {
            "task_id": task_id,
            "task_type": rr.task_type,
            "source": source_rel,
            "detected_signal": rr.detected_signal,
            "allowed_paths": rr.allowed_paths,
            "forbidden_paths": rr.forbidden_paths,
            "agent_allowed": rr.agent_allowed,
            "status": "QUEUED",
            "canonical_key": ck,
            "input_type": rr.input_type,
        }

        if args.dry_run:
            print(
                "DRY_RUN_ENQUEUE "
                f"rel={rel} task_id={task['task_id']} task_type={task['task_type']} "
                f"signal={task['detected_signal']}"
            )
        else:
            outp = write_task(task_queue_dir, task)
            existing_keys.add(ck)
            created += 1
            print(
                f"ENQUEUED out={outp.relative_to(repo_root)} "
                f"task_id={task['task_id']} task_type={task['task_type']} "
                f"signal={task['detected_signal']}"
            )

    print(f"summary: created={created} skipped_output_idempotent={skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
