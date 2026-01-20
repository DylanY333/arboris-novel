#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional


def _read_json(path: Path) -> Dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise FileNotFoundError(f"Task map not found: {path}")
    except json.JSONDecodeError as exc:
        raise ValueError(f"Task map JSON invalid: {path} ({exc})")


def _tracks_by_name(tracks: Any) -> Dict[str, int]:
    if not isinstance(tracks, dict):
        return {}
    counts: Dict[str, int] = {}
    for name, items in tracks.items():
        if isinstance(items, list):
            counts[str(name)] = len(items)
        else:
            counts[str(name)] = 0
    return counts


def _tasks_by_status(tasks: Any) -> Dict[str, int]:
    if not isinstance(tasks, list):
        return {}
    counter: Counter[str] = Counter()
    for task in tasks:
        if not isinstance(task, dict):
            counter["UNKNOWN"] += 1
            continue
        status = task.get("status") or "UNKNOWN"
        counter[str(status)] += 1
    return dict(counter)


def _json_line(value: Any) -> str:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"))


def reconcile(task_map: Dict[str, Any]) -> Dict[str, Any]:
    tracks = task_map.get("tracks", {})
    tasks = task_map.get("tasks", [])

    tracks_by_name = _tracks_by_name(tracks)
    tasks_by_status = _tasks_by_status(tasks)

    tracks_total = sum(tracks_by_name.values())
    tasks_total = len(tasks) if isinstance(tasks, list) else 0

    tracks_present = isinstance(tracks, dict) and len(tracks_by_name) > 0
    if tracks_present:
        authoritative = "tracks"
        backlog_total = tracks_total
        backlog_by_track = tracks_by_name
    else:
        authoritative = "tasks"
        backlog_total = tasks_total
        backlog_by_track = {}

    reason: Optional[str] = None
    if tracks_total > 0 and tasks_total < tracks_total:
        reason = "TASKMAP_SCHEMA_MISMATCH"

    return {
        "schema_version": "taskmap_reconciliation_v1",
        "authoritative_source": authoritative,
        "backlog_total": backlog_total,
        "backlog_by_track": backlog_by_track,
        "backlog_by_status": tasks_by_status,
        "tasks_total": tasks_total,
        "tracks_total": tracks_total,
        "tracks_by_name": tracks_by_name,
        "tasks_by_status": tasks_by_status,
        "reason": reason,
    }


def _print_guard_lines(payload: Dict[str, Any]) -> None:
    print(f"AUTHORITATIVE_SOURCE={payload['authoritative_source']}")
    print(f"BACKLOG_TOTAL={payload['backlog_total']}")
    print(f"BACKLOG_BY_TRACK={_json_line(payload['backlog_by_track'])}")
    print(f"BACKLOG_BY_STATUS={_json_line(payload['backlog_by_status'])}")
    if payload.get("reason"):
        print(f"REASON={payload['reason']}")


def _write_evidence(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_json_line(payload) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Reconcile task map tracks vs tasks.")
    parser.add_argument(
        "--task-map",
        default="task_registry/overall_task_map_v2.json",
        help="Path to task map JSON.",
    )
    parser.add_argument(
        "--evidence",
        default=None,
        help="Optional evidence JSON output path.",
    )
    args = parser.parse_args()

    try:
        task_map = _read_json(Path(args.task_map))
    except (FileNotFoundError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        return 1

    payload = reconcile(task_map)
    _print_guard_lines(payload)

    if args.evidence:
        _write_evidence(Path(args.evidence), payload)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
