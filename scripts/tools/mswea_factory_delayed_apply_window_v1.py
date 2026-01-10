#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None


def _now(tz):
    return datetime.now(tz=tz)


def _parse_dt(value: str, tz) -> datetime:
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        if tz is None:
            raise ValueError("timezone required for naive datetime")
        return parsed.replace(tzinfo=tz)
    return parsed


def _resolve_tz(name: Optional[str]):
    if name is None:
        return ZoneInfo("UTC") if ZoneInfo else None
    if ZoneInfo is None:
        raise ValueError("zoneinfo not available")
    return ZoneInfo(name)


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA delayed apply window v1")
    parser.add_argument("--factory-root", required=True)
    parser.add_argument("--target-id", required=True)
    parser.add_argument("--window-start", required=True)
    parser.add_argument("--window-end", required=True)
    parser.add_argument("--timezone", default="UTC")
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    tz = _resolve_tz(args.timezone)
    start = _parse_dt(args.window_start, tz)
    end = _parse_dt(args.window_end, tz)
    now = _now(tz)

    window_open = start <= now <= end
    status = "OPEN" if window_open else "CLOSED"
    plan_status = "READY" if window_open else "BLOCKED"

    payload = {
        "schema_version": "delayed_apply_window_plan_v1",
        "target_id": args.target_id,
        "window_start": start.isoformat(),
        "window_end": end.isoformat(),
        "timezone": args.timezone,
        "window_status": status,
        "plan_status": plan_status,
    }

    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    plan_path = dashboards_dir / "delayed_apply_window_plan_v1.json"
    plan_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    print("DELAYED_WINDOW_VERSION=v1")
    print(f"WINDOW_STATUS={status}")
    print(f"PLAN_STATUS={plan_status}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
