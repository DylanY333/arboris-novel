#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Iterable, Optional


def _load_daemon_log(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            rows.append({"raw": line})
    return rows


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="MSWEA factory self healthcheck v1")
    parser.add_argument("--factory-root", required=True)
    return parser.parse_args(argv)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    factory_root = Path(args.factory_root).expanduser().resolve()
    daemon_log = factory_root / "dashboards" / "daemon_log_v1.jsonl"
    rows = _load_daemon_log(daemon_log)

    violations = []
    for entry in rows:
        gate = entry.get("self_exec_gate") or {}
        project_type = str(gate.get("project_type", ""))
        approval = str(gate.get("approval", ""))
        apply_window = str(gate.get("apply_window", ""))
        exec_allowed = str(gate.get("exec_allowed", "0"))
        if exec_allowed == "1":
            if project_type == "SYSTEM" and approval != "APPROVED":
                violations.append("SYSTEM_UNAPPROVED_TASK")
            if apply_window != "OPEN":
                violations.append("APPLY_WINDOW_BYPASS")
        if not gate:
            violations.append("AUDIT_MISSING")

    status = "PASS" if not violations else "FAIL"
    dashboards_dir = factory_root / "dashboards"
    dashboards_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": "self_healthcheck_v1",
        "status": status,
        "violations": violations,
    }
    (dashboards_dir / "self_healthcheck_v1.json").write_text(
        json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    md_lines = ["# Factory Self Healthcheck v1", "", f"STATUS={status}", ""]
    if violations:
        for violation in violations:
            md_lines.append(f"- {violation}")
    else:
        md_lines.append("- none")
    (dashboards_dir / "self_healthcheck_v1.md").write_text(
        "\n".join(md_lines) + "\n", encoding="utf-8"
    )

    print(f"HEALTHCHECK_STATUS={status}")
    print(f"VIOLATION_COUNT={len(violations)}")
    for violation in violations:
        print(f"VIOLATION={violation}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
