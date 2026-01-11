#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Optional


def _parse_time(value: str) -> Optional[datetime]:
    if not value:
        return None
    cleaned = value.replace("Z", "+00:00")
    try:
        return datetime.fromisoformat(cleaned)
    except ValueError:
        return None


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory decision aging v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--threshold-days", type=int, default=7)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    decisions_dir = factory_root / "decision_inbox" / "decisions"
    decisions_dir.mkdir(parents=True, exist_ok=True)

    now = datetime.now(timezone.utc)
    reminders = []
    for path in sorted(decisions_dir.glob("*.json")):
        payload = json.loads(path.read_text(encoding="utf-8"))
        status = str(payload.get("status", "PENDING")).upper()
        created_at = _parse_time(str(payload.get("created_at", "")))
        if status != "PENDING" or created_at is None:
            continue
        age_days = (now - created_at).days
        if age_days > args.threshold_days:
            reminders.append(
                {
                    "decision_id": payload.get("decision_id", path.stem),
                    "age_days": age_days,
                    "status": status,
                }
            )

    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": "decision_reminders_v1",
        "generated_at": now.isoformat(),
        "threshold_days": args.threshold_days,
        "reminders": reminders,
    }
    (dashboards_dir / "decision_reminders_v1.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    md_lines = ["# Decision Reminders v1", "", f"REMINDER_COUNT={len(reminders)}", ""]
    for reminder in reminders:
        md_lines.append(f"- {reminder['decision_id']} age_days={reminder['age_days']}")
    if not reminders:
        md_lines.append("- none")
    (dashboards_dir / "decision_reminders_v1.md").write_text(
        "\n".join(md_lines) + "\n", encoding="utf-8"
    )

    print(f"REMINDER_COUNT={len(reminders)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
