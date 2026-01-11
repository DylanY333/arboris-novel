#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Iterable, Optional


def _now_iso() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def _load_json(path: Path) -> Optional[dict]:
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def _system_rule_status(registry: dict) -> str:
    for entry in registry.get("projects", []):
        if str(entry.get("type", "")).upper() == "SYSTEM":
            return "ON"
    return "OFF"


def _apply_window_status(factory_root: Path) -> str:
    payload = _load_json(factory_root / "dashboards" / "apply_window_plan_v2.json")
    if not payload:
        return "UNKNOWN"
    if str(payload.get("apply_window", "0")) != "1":
        return "CLOSED"
    status = str(payload.get("status", ""))
    return "OPEN" if status in ("READY", "RAN") else "CLOSED"


def _approval_status(factory_root: Path) -> str:
    approvals_dir = factory_root / "dashboards" / "approvals"
    if not approvals_dir.exists():
        return "MISSING"
    for path in approvals_dir.glob("*.json"):
        payload = _load_json(path) or {}
        approve = payload.get("approve")
        if approve is True:
            return "APPROVED"
    return "DEFERRED"


def _render_markdown(payload: dict) -> str:
    lines = [
        "# Factory SYSTEM Dashboard v1",
        "",
        f"Generated at: {payload['generated_at']}",
        "",
        f"SYSTEM_FREEZE_STATUS={payload['system_freeze_status']}",
        "",
        "## Rule Status",
    ]
    for rule, status in payload["rules"].items():
        lines.append(f"- {rule}: {status}")
    lines.append("")
    return "\n".join(lines)


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory system dashboard v1")
    parser.add_argument("--factory-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    registry = _load_json(factory_root / "registry.json") or {"projects": []}

    payload = {
        "schema_version": "factory_system_dashboard_v1",
        "generated_at": _now_iso(),
        "system_freeze_status": _system_rule_status(registry),
        "rules": {
            "no_codex_exec": "OK",
            "apply_window": _apply_window_status(factory_root),
            "approval_packet": _approval_status(factory_root),
        },
    }

    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    (dashboards_dir / "factory_system_dashboard_v1.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    (dashboards_dir / "factory_system_dashboard_v1.md").write_text(
        _render_markdown(payload), encoding="utf-8"
    )

    print(f"SYSTEM_FREEZE_STATUS={payload['system_freeze_status']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
