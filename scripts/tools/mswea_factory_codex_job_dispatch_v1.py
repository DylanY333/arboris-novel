#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Iterable, Optional


_DEFAULT_REQUIRED_OUTPUTS = [
    "file_path_list",
    "unified_diffs",
    "out_of_band_execution_plan",
]


def _print_status(
    result: str,
    reason_code: str,
    queue_path: str,
    output_dir: str,
    written: int,
    skipped: int,
) -> None:
    print(f"RESULT={result}")
    print(f"REASON_CODE={reason_code}")
    print(f"QUEUE_PATH={queue_path}")
    print(f"OUTPUT_DIR={output_dir}")
    print(f"JOBS_WRITTEN={written}")
    print(f"JOBS_SKIPPED={skipped}")


def _load_queue(path: Path) -> tuple[list[dict], str | None]:
    if not path.exists():
        return [], "RUNTIME_QUEUE_MISSING"
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return [], "RUNTIME_QUEUE_INVALID"

    candidates = payload.get("candidates")
    if isinstance(candidates, list):
        return [item for item in candidates if isinstance(item, dict)], None
    return [], None


def _ensure_list(value: object) -> list:
    if isinstance(value, list):
        return value
    return []


def _job_payload(candidate: dict) -> dict:
    required_outputs = candidate.get("required_outputs")
    if not isinstance(required_outputs, list):
        required_outputs = list(_DEFAULT_REQUIRED_OUTPUTS)

    return {
        "job_id": candidate["task_id"],
        "task_id": candidate["task_id"],
        "mode": candidate.get("mode") or "TASKCARD_EXEC_IMPL",
        "scope_lock": _ensure_list(candidate.get("scope_lock")),
        "required_outputs": required_outputs,
    }


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory codex job dispatch v1")
    parser.add_argument("--factory-root", required=True, help="Factory root path.")
    parser.add_argument("--next-batch-size", type=int, default=10, help="Emit at most N jobs. 0 disables truncation.")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    queue_path = factory_root / "task_registry" / "runtime_queue_v1.json"
    output_dir = factory_root / "decision_inbox" / "codex_jobs"
    done_dir = factory_root / "decision_inbox" / "codex_jobs_done"

    candidates, error = _load_queue(queue_path)
    if error:
        _print_status("FAIL", error, str(queue_path), str(output_dir), 0, 0)
        return 2 if error == "RUNTIME_QUEUE_MISSING" else 1

    written = 0
    skipped = 0
    batch_size = args.next_batch_size
    if batch_size > 0:
        candidates = candidates[:batch_size]

    output_dir.mkdir(parents=True, exist_ok=True)

    for candidate in candidates:
        task_id = candidate.get("task_id")
        if not isinstance(task_id, str) or not task_id:
            skipped += 1
            continue
        job_id = task_id
        job_path = output_dir / f"{job_id}.json"
        done_path = done_dir / f"{job_id}.json"
        if job_path.exists() or done_path.exists():
            skipped += 1
            continue

        payload = _job_payload({**candidate, "task_id": task_id})
        job_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        written += 1

    _print_status("PASS", "OK", str(queue_path), str(output_dir), written, skipped)
    return 0


if __name__ == "__main__":
    sys.exit(main())
