#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, List, Optional, Tuple


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> Optional[dict]:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return None


def _find_latest(factory_root: Path, pattern: str) -> Optional[Path]:
    candidates = sorted(factory_root.rglob(pattern))
    return candidates[-1] if candidates else None


def _load_tasks(snapshot_path: Optional[Path]) -> List[dict]:
    if not snapshot_path:
        return []
    payload = _read_json(snapshot_path) or {}
    tasks = payload.get("tasks", [])
    return tasks if isinstance(tasks, list) else []


def _status_counts(tasks: List[dict]) -> Tuple[int, int, int, int]:
    total = len(tasks)
    ready = 0
    blocked = 0
    failed = 0
    done = 0
    for task in tasks:
        status = str(task.get("status", "")).upper()
        if status == "READY":
            ready += 1
        elif status == "BLOCKED":
            blocked += 1
        elif status == "FAILED":
            failed += 1
        elif status == "DONE":
            done += 1
    return total, ready, blocked, failed, done


def _load_ledger(ledger_path: Optional[Path]) -> List[dict]:
    if not ledger_path or not ledger_path.exists():
        return []
    payload = _read_json(ledger_path) or {}
    if isinstance(payload, list):
        return payload
    events = payload.get("events") if isinstance(payload, dict) else None
    return events if isinstance(events, list) else []


def _avg_wait_to_apply_minutes(events: List[dict]) -> float:
    waits: List[float] = []
    by_task = {}
    for event in events:
        task_id = str(event.get("task_id", ""))
        event_type = str(event.get("event", "")).upper()
        timestamp = event.get("timestamp")
        if not task_id or not timestamp:
            continue
        by_task.setdefault(task_id, {})[event_type] = timestamp
    for task_id, values in by_task.items():
        enqueued = values.get("ENQUEUED")
        applied = values.get("APPLIED")
        if enqueued and applied:
            try:
                start = datetime.fromisoformat(enqueued)
                end = datetime.fromisoformat(applied)
                waits.append((end - start).total_seconds() / 60.0)
            except ValueError:
                continue
    return round(sum(waits) / len(waits), 2) if waits else 0.0


def _mttr_minutes(events: List[dict]) -> float:
    durations: List[float] = []
    by_task = {}
    for event in events:
        task_id = str(event.get("task_id", ""))
        event_type = str(event.get("event", "")).upper()
        timestamp = event.get("timestamp")
        if not task_id or not timestamp:
            continue
        by_task.setdefault(task_id, {})[event_type] = timestamp
    for task_id, values in by_task.items():
        fail_time = values.get("FAIL")
        fix_time = values.get("FIXED") or values.get("DONE")
        if fail_time and fix_time:
            try:
                start = datetime.fromisoformat(fail_time)
                end = datetime.fromisoformat(fix_time)
                durations.append((end - start).total_seconds() / 60.0)
            except ValueError:
                continue
    return round(sum(durations) / len(durations), 2) if durations else 0.0


def _write_outputs(factory_root: Path, payload: dict) -> None:
    dashboards = factory_root / "dashboards"
    dashboards.mkdir(parents=True, exist_ok=True)
    json_path = dashboards / "factory_metrics_weekly_v1.json"
    md_path = dashboards / "factory_metrics_weekly_v1.md"

    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# Factory Metrics Weekly v1",
        "",
        f"total_tasks={payload['total_tasks']}",
        f"ready_tasks={payload['ready_tasks']}",
        f"blocked_tasks={payload['blocked_tasks']}",
        f"failed_tasks={payload['failed_tasks']}",
        f"success_rate={payload['success_rate']}",
        f"avg_wait_to_apply_minutes={payload['avg_wait_to_apply_minutes']}",
        f"mttr_minutes={payload['mttr_minutes']}",
    ]
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory metrics v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--snapshot-path")
    parser.add_argument("--ledger-path")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()

    snapshot_path = Path(args.snapshot_path).expanduser().resolve() if args.snapshot_path else None
    if not snapshot_path:
        snapshot_path = _find_latest(factory_root, "roadmap_snapshot_v*.json")
    ledger_path = Path(args.ledger_path).expanduser().resolve() if args.ledger_path else _find_latest(factory_root, "task_ledger_v*.json")

    tasks = _load_tasks(snapshot_path)
    total, ready, blocked, failed, done = _status_counts(tasks)
    success_rate = round(done / total, 4) if total else 0.0

    events = _load_ledger(ledger_path)
    avg_wait = _avg_wait_to_apply_minutes(events)
    mttr = _mttr_minutes(events)

    payload = {
        "schema_version": "factory_metrics_weekly_v1",
        "generated_at": _now_iso(),
        "total_tasks": total,
        "ready_tasks": ready,
        "blocked_tasks": blocked,
        "failed_tasks": failed,
        "success_rate": success_rate,
        "avg_wait_to_apply_minutes": avg_wait,
        "mttr_minutes": mttr,
    }

    _write_outputs(factory_root, payload)

    print(f"total_tasks={total}")
    print(f"ready_tasks={ready}")
    print(f"blocked_tasks={blocked}")
    print(f"failed_tasks={failed}")
    print(f"success_rate={success_rate}")
    print(f"avg_wait_to_apply_minutes={avg_wait}")
    print(f"mttr_minutes={mttr}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
