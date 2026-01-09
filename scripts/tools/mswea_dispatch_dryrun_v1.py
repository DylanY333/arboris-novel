#!/usr/bin/env python3
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any, Dict, List


def _read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _append_jsonl(path: Path, payload: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    line = json.dumps(payload, sort_keys=True)
    with path.open("a", encoding="utf-8") as handle:
        handle.write(line + "\n")


def dryrun_dispatch(artifacts_root: Path) -> List[str]:
    plan_path = artifacts_root / "mswea" / "schedule" / "dispatch_plan_v1.json"
    plan = _read_json(plan_path) if plan_path.is_file() else {"global_top": []}
    commands = []
    for item in plan.get("global_top", []):
        task_id = item.get("task_id", "")
        if not task_id:
            continue
        commands.append(
            f"python3 scripts/tools/mswea_runner_v2.py --task-id {task_id}"
        )

    audit_path = artifacts_root / "mswea" / "schedule" / "dispatch_audit_v1.jsonl"
    _append_jsonl(
        audit_path,
        {
            "schema_version": "dispatch_audit_v1",
            "mode": "DRY_RUN",
            "commands": commands,
        },
    )
    return commands


def main() -> int:
    artifacts_root = Path(os.environ.get("MSWEA_ARTIFACTS_ROOT", Path.cwd() / "artifacts"))
    commands = dryrun_dispatch(artifacts_root)
    for command in commands:
        print(command)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
