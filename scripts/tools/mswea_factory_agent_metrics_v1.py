#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, Optional, Tuple


def _read_json(path: Path) -> Optional[dict]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, FileNotFoundError):
        return None


def _count_inbox(artifacts_root: Path) -> int:
    inbox_dir = artifacts_root / "agent_inbox_v1" / "entries"
    if not inbox_dir.exists():
        return 0
    return len(list(inbox_dir.glob("*.json")))


def _lint_stats(factory_root: Path) -> Tuple[int, int]:
    lint_files = list(factory_root.rglob("agent_output_lint_v1.json"))
    total = 0
    fails = 0
    for path in lint_files:
        payload = _read_json(path)
        if not payload:
            continue
        total += 1
        if payload.get("matches"):
            fails += 1
    return total, fails


def _approval_stats(factory_root: Path) -> Tuple[int, int]:
    approvals_dir = factory_root / "dashboards" / "approvals"
    if not approvals_dir.exists():
        return 0, 0
    total = 0
    approved = 0
    for path in approvals_dir.glob("*.json"):
        payload = _read_json(path)
        if not payload:
            continue
        total += 1
        status = str(payload.get("status", "")).upper()
        if status == "APPROVED":
            approved += 1
    return total, approved


def _apply_stats(factory_root: Path) -> Tuple[int, int]:
    dashboards = factory_root / "dashboards"
    plan_path = dashboards / "apply_window_plan_v2.json"
    payload = _read_json(plan_path)
    if not payload:
        return 0, 0
    status = str(payload.get("status", "")).upper()
    ready = 1 if status == "READY" else 0
    ran = 1 if status == "RAN" else 0
    return ready, ran


def _write_outputs(factory_root: Path, payload: dict) -> None:
    dashboards = factory_root / "dashboards"
    dashboards.mkdir(parents=True, exist_ok=True)
    json_path = dashboards / "agent_metrics_v1.json"
    md_path = dashboards / "agent_metrics_v1.md"

    json_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    lines = [
        "# Agent Metrics v1",
        "",
        f"DESCRIPTORS_TOTAL={payload['descriptors_total']}",
        f"LINT_FAIL_RATE={payload['lint_fail_rate']}",
        f"APPROVAL_RATE={payload['approval_rate']}",
        f"APPLY_READY_COUNT={payload['apply_ready_count']}",
        f"APPLY_RAN_COUNT={payload['apply_ran_count']}",
    ]
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory agent metrics v1")
    parser.add_argument("--factory-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    artifacts_root = factory_root / "artifacts"

    descriptors_total = _count_inbox(artifacts_root)
    lint_total, lint_fails = _lint_stats(factory_root)
    approval_total, approvals = _approval_stats(factory_root)
    apply_ready_count, apply_ran_count = _apply_stats(factory_root)

    lint_fail_rate = round(lint_fails / lint_total, 4) if lint_total else 0.0
    approval_rate = round(approvals / approval_total, 4) if approval_total else 0.0

    payload = {
        "schema_version": "agent_metrics_v1",
        "descriptors_total": descriptors_total,
        "lint_fail_rate": lint_fail_rate,
        "approval_rate": approval_rate,
        "apply_ready_count": apply_ready_count,
        "apply_ran_count": apply_ran_count,
    }

    _write_outputs(factory_root, payload)

    print(f"DESCRIPTORS_TOTAL={descriptors_total}")
    print(f"LINT_FAIL_RATE={lint_fail_rate}")
    print(f"APPROVAL_RATE={approval_rate}")
    print(f"APPLY_READY_COUNT={apply_ready_count}")
    print(f"APPLY_RAN_COUNT={apply_ran_count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
