#!/usr/bin/env python3
"""W3 L2B generator: convert queued tasks into L2B worktrees + prompts."""
from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Tuple


ROOT = Path(__file__).resolve().parents[2]
QUEUE_DIR = ROOT / "artifacts" / "w3_queue" / "spec_only"
OUT_ROOT = ROOT / "artifacts" / "w3_l2b"
ROUTER_SSOT = ROOT / "docs" / "mswea" / "contracts" / "w3_router_policy_ssot_v1.md"
EXEC_SSOT = ROOT / "docs" / "mswea" / "contracts" / "codex_taskcard_execution_ssot_v1.md"

ALLOWED_PATHS = ["docs/"]
FORBIDDEN_PATHS = [
    "backend/",
    "frontend/",
    "scripts/",
    "tools/",
    "artifacts/",
    "~/.config/plane/token",
    "~/mswea_runner_surface/**",
    "/tmp/close-loop-runner/**",
]


class GeneratorError(Exception):
    """Raised when generator preconditions fail."""


def load_router_ssot() -> None:
    text = ROUTER_SSOT.read_text(encoding="utf-8")
    if "Ready for L2B" not in text or "L2B" not in text:
        raise GeneratorError("router_missing_l2b_route")


def load_exec_ssot() -> None:
    if not EXEC_SSOT.is_file():
        raise GeneratorError("missing_codex_taskcard_execution_ssot")


def read_queue_items() -> List[Dict]:
    if not QUEUE_DIR.is_dir():
        return []
    items: List[Dict] = []
    for path in sorted(QUEUE_DIR.glob("*.json")):
        items.append(json.loads(path.read_text(encoding="utf-8")))
    return items


def create_worktree(path: Path) -> None:
    subprocess.run(
        ["git", "-C", str(ROOT), "worktree", "add", "--detach", str(path), "HEAD"],
        check=True,
        capture_output=True,
        text=True,
    )


def write_prompt(prompt_path: Path, task_id: str, plane_wid: str) -> None:
    lines = [
        f"Task ID: {task_id}",
        f"Plane WID: {plane_wid}",
        "Router route = L2B",
        "Scope Lock:",
        json.dumps(
            {"allowed_paths": ALLOWED_PATHS, "forbidden_paths": FORBIDDEN_PATHS},
            sort_keys=True,
        ),
        "You are Codex. Generate a patch in the worktree; do not apply to main repo.",
        "Do not modify files outside allowed paths.",
        "Do not run tests. Do not commit.",
    ]
    prompt_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_meta(meta_path: Path, task_id: str, worktree: Path, prompt: Path) -> None:
    payload = {
        "task_id": task_id,
        "route": "L2B",
        "worktree_path": str(worktree),
        "prompt_path": str(prompt),
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }
    meta_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def generate_for_task(item: Dict) -> Tuple[Path, Path]:
    task_id = str(item.get("task_id") or item.get("plane_wid") or "unknown")
    plane_wid = str(item.get("plane_wid") or item.get("task_id") or "unknown")
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    base = OUT_ROOT / task_id / ts
    repo = base / "repo"
    prompt = base / "prompt.txt"
    meta = base / "meta.json"
    base.mkdir(parents=True, exist_ok=True)
    create_worktree(repo)
    write_prompt(prompt, task_id, plane_wid)
    write_meta(meta, task_id, repo, prompt)
    return repo, prompt


def main() -> int:
    try:
        load_router_ssot()
        load_exec_ssot()
    except Exception as exc:
        print(f"RESULT=FAIL reason={exc}")
        return 1

    items = read_queue_items()
    worktrees_created = 0
    prompts_created = 0

    for item in items:
        repo, prompt = generate_for_task(item)
        if repo.exists():
            worktrees_created += 1
        if prompt.exists():
            prompts_created += 1

    print("GENERATOR_RUN=OK")
    print(f"TASKS_CONSUMED={len(items)}")
    print(f"WORKTREES_CREATED={worktrees_created}")
    print(f"PROMPTS_CREATED={prompts_created}")
    print("NO_CODE_EXECUTION=true")
    print("RESULT=PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
