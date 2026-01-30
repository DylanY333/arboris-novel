#!/usr/bin/env python3
"""
Deterministic Wave2 TaskCard → Codex job compiler.

Reads the Wave2 TaskMap JSON from the user's Plane import directory
(`~/plane_import/wave2_taskmap_v1.json`), falling back to the repo root
`wave2_taskmap_v1.json` when the home copy is absent. For each task, the
compiler writes a Codex job JSON into `data/codex_jobs/<TASK_ID>.job.json`.

Constraints (from TaskCard W2-02):
- No Plane API usage; purely local compilation.
- Deterministic: same task map produces identical job JSON payloads.
- Scope Lock defaults are conservative until individualized per task.
- gates_v1 commands are frozen by the W2-01 SSOT and must be embedded
  verbatim in every job.
"""

from __future__ import annotations

import json
import os
from copy import deepcopy
from pathlib import Path
from typing import Dict, List


GATE_ORDER = ["G0", "G1", "G2", "G3"]

GATES_V1 = {
    "required": True,
    "order": GATE_ORDER,
    "commands": {
        "G0": "bash scripts/dev/wave2_gates.sh g0",
        "G1": "bash scripts/dev/wave2_gates.sh g1",
        "G2": "bash scripts/dev/wave2_gates.sh g2",
        "G3": "bash scripts/dev/wave2_gates.sh g3",
    },
    "all": "bash scripts/dev/wave2_gates.sh all",
    "stop_on_fail": True,
    "evidence_required": True,
}

DEFAULT_ALLOWED_PATHS = ["backend/", "frontend/", "scripts/", "docs/", "data/"]
DEFAULT_FORBIDDEN_PATHS = [
    "~/.config/plane/token",
    "~/mswea_runner_surface/**",
    "/tmp/close-loop-runner/**",
]

EVIDENCE_TEMPLATE = {
    gate: {"stdout_path": None, "exit_code": None, "diff": None, "receipt": None}
    for gate in GATE_ORDER
}


def repo_root() -> Path:
    """Resolve the repository root (two levels above this file)."""

    return Path(__file__).resolve().parents[2]


def get_taskmap_path(root: Path) -> Path:
    """
    Decide which task map to use.

    Priority:
    1) ~/plane_import/wave2_taskmap_v1.json
    2) <repo>/wave2_taskmap_v1.json

    Raises FileNotFoundError if neither exists.
    """

    home_path = Path(os.path.expanduser("~/plane_import/wave2_taskmap_v1.json"))
    fallback_path = root / "wave2_taskmap_v1.json"

    if home_path.exists():
        return home_path
    if fallback_path.exists():
        return fallback_path
    raise FileNotFoundError(
        "Missing wave2_taskmap_v1.json in both ~/plane_import and repo root"
    )


def load_tasks(taskmap_path: Path) -> List[Dict]:
    """Load and validate the task list from the chosen task map."""

    with taskmap_path.open("r", encoding="utf-8") as f:
        payload = json.load(f)

    tasks = payload.get("tasks")
    if not isinstance(tasks, list):
        raise ValueError("Task map missing 'tasks' list")

    return tasks


def build_job(task: Dict) -> Dict:
    """Construct a codex_job_v1 payload for a single task."""

    task_id = task["task_id"]

    job = {
        "task_id": task_id,
        "title": task.get("title"),
        "summary": task.get("summary"),
        "project": task.get("project"),
        "type": task.get("type"),
        "depends_on": task.get("depends_on", []),
        "role": "codex_builder",
        "scope_lock": {
            "allowed_paths": DEFAULT_ALLOWED_PATHS,
            "forbidden_paths": DEFAULT_FORBIDDEN_PATHS,
            "expected_outputs": [],
        },
        "gates_v1": GATES_V1,
        "evidence": deepcopy(EVIDENCE_TEMPLATE),
    }

    return job


def write_jobs(tasks: List[Dict], output_dir: Path) -> int:
    """Write one job file per task. Returns number of jobs written."""

    output_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    for task in sorted(tasks, key=lambda t: t.get("task_id", "")):
        job = build_job(task)
        target = output_dir / f"{task['task_id']}.job.json"
        with target.open("w", encoding="utf-8") as f:
            json.dump(job, f, indent=2, sort_keys=True)
            f.write("\n")
        count += 1

    return count


def main() -> None:
    root = repo_root()
    taskmap_path = get_taskmap_path(root)
    print(f"Using task map: {taskmap_path}")

    tasks = load_tasks(taskmap_path)
    jobs_written = write_jobs(tasks, root / "data" / "codex_jobs")

    print(f"JOBS_WRITTEN={jobs_written}")


if __name__ == "__main__":
    main()
