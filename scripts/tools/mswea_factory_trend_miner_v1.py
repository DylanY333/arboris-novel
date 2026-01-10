#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, List, Optional, Tuple


def _now() -> datetime:
    return datetime.now(timezone.utc)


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


def _load_ledger(ledger_path: Optional[Path]) -> List[dict]:
    if not ledger_path or not ledger_path.exists():
        return []
    payload = _read_json(ledger_path) or {}
    if isinstance(payload, list):
        return payload
    events = payload.get("events") if isinstance(payload, dict) else None
    return events if isinstance(events, list) else []


def _top_counts(items: List[str], limit: int = 3) -> List[Tuple[str, int]]:
    counts: dict[str, int] = {}
    for item in items:
        counts[item] = counts.get(item, 0) + 1
    return sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))[:limit]


def _blocked_reasons(tasks: List[dict]) -> List[str]:
    reasons = []
    for task in tasks:
        if not isinstance(task, dict):
            continue
        if str(task.get("status", "")).upper() == "BLOCKED":
            reason = str(task.get("blocked_reason", "unknown"))
            reasons.append(reason)
    return reasons


def _failed_reasons(events: List[dict]) -> List[str]:
    reasons = []
    for event in events:
        if str(event.get("event", "")).upper() == "FAIL":
            reason = str(event.get("reason", "unknown"))
            reasons.append(reason)
    return reasons


def _guard_hits(events: List[dict]) -> List[str]:
    guards = []
    for event in events:
        guard = event.get("guard")
        if guard:
            guards.append(str(guard))
    return guards


def _long_blocked(tasks: List[dict], now: datetime, days: int) -> List[str]:
    long_tasks = []
    for task in tasks:
        if not isinstance(task, dict):
            continue
        if str(task.get("status", "")).upper() != "BLOCKED":
            continue
        since = task.get("blocked_since")
        if not since:
            continue
        try:
            since_dt = datetime.fromisoformat(str(since))
        except ValueError:
            continue
        delta = now - since_dt
        if delta.days >= days:
            long_tasks.append(str(task.get("task_id", "")))
    return sorted({task for task in long_tasks if task})


def _render_markdown(payload: dict) -> str:
    lines = [
        "# Factory Trends v1",
        "",
        "## Top 3 Governance Improvements",
    ]
    improvements = payload.get("top_improvements", [])
    if improvements:
        for idx, item in enumerate(improvements, start=1):
            lines.append(f"{idx}. {item}")
    else:
        lines.append("1. none")
        lines.append("2. none")
        lines.append("3. none")
    return "\n".join(lines) + "\n"


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory trend miner v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--snapshot-path")
    parser.add_argument("--ledger-path")
    parser.add_argument("--now-iso")
    parser.add_argument("--blocked-days", type=int, default=7)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    now = datetime.fromisoformat(args.now_iso) if args.now_iso else _now()

    snapshot_path = Path(args.snapshot_path).expanduser().resolve() if args.snapshot_path else None
    if not snapshot_path:
        snapshot_path = _find_latest(factory_root, "roadmap_snapshot_v*.json")
    ledger_path = Path(args.ledger_path).expanduser().resolve() if args.ledger_path else _find_latest(factory_root, "task_ledger_v*.json")

    tasks = _load_tasks(snapshot_path)
    events = _load_ledger(ledger_path)

    blocked_top = _top_counts(_blocked_reasons(tasks))
    failed_top = _top_counts(_failed_reasons(events))
    guard_top = _top_counts(_guard_hits(events))
    long_blocked = _long_blocked(tasks, now, args.blocked_days)

    improvements: List[str] = []
    if failed_top:
        improvements.append(f"high-frequency fail: {failed_top[0][0]}")
    if long_blocked:
        improvements.append(f"long blocked: {long_blocked[0]}")
    if guard_top:
        improvements.append(f"repeated guard: {guard_top[0][0]}")

    while len(improvements) < 3:
        improvements.append("none")

    payload = {
        "schema_version": "factory_trends_v1",
        "generated_at": now.isoformat(),
        "top_blocked_reasons": blocked_top,
        "top_failed_reasons": failed_top,
        "top_guard_hits": guard_top,
        "long_blocked_tasks": long_blocked,
        "top_improvements": improvements[:3],
    }

    dashboards = factory_root / "dashboards"
    dashboards.mkdir(parents=True, exist_ok=True)
    json_path = dashboards / "factory_trends_v1.json"
    md_path = dashboards / "factory_trends_v1.md"

    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    md_path.write_text(_render_markdown(payload), encoding="utf-8")

    print("TRENDS_VERSION=v1")
    print(f"TRENDS_PATH={json_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
