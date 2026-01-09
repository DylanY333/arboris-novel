from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List

from tools.mswea.mswea_core.schedule.priority_scorer_v1 import score_task


def _read_json(path: Path) -> Dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _score_queue(queue: List[str], context: Dict[str, Any]) -> List[Dict[str, Any]]:
    scored = []
    for task_id in queue:
        ctx = context.get(task_id, {})
        score = score_task(task_id, ctx)
        scored.append({"task_id": task_id, "score": score, "context": ctx})
    scored.sort(key=lambda item: (-item["score"], item["task_id"]))
    return scored


def build_dispatch_plan(
    artifacts_root: str | Path,
    context: Dict[str, Any],
    per_queue: int = 5,
) -> Dict[str, Any]:
    artifacts_path = Path(artifacts_root)
    queue_path = artifacts_path / "mswea" / "schedule" / "queue_v1.json"
    queue_data = _read_json(queue_path) if queue_path.is_file() else {"queues": {}}

    queues = queue_data.get("queues", {})
    locked_count = queue_data.get("locked_count", 0)

    plan: Dict[str, Any] = {
        "schema_version": "dispatch_plan_v1",
        "queues": {},
        "locked_count": locked_count,
        "global_top": [],
    }

    global_items: List[Dict[str, Any]] = []
    for queue_name in sorted(queues.keys()):
        queue = queues.get(queue_name, [])
        scored = _score_queue(queue, context)
        selected = scored[:per_queue]
        overflow = scored[per_queue:]
        plan["queues"][queue_name] = {
            "selected": selected,
            "overflow": overflow,
        }
        global_items.extend(scored)

    global_items.sort(key=lambda item: (-item["score"], item["task_id"]))
    plan["global_top"] = global_items[:per_queue]

    output_root = artifacts_path / "mswea" / "schedule"
    output_root.mkdir(parents=True, exist_ok=True)
    json_path = output_root / "dispatch_plan_v1.json"
    md_path = output_root / "dispatch_plan_v1.md"

    json_path.write_text(json.dumps(plan, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    lines = [
        "# Dispatch Plan v1",
        "",
        f"Locked tasks count: {locked_count}",
        "",
        "## Global Top",
    ]
    for item in plan["global_top"]:
        lines.append(f"- {item['task_id']} (score={item['score']})")

    for queue_name in sorted(plan["queues"].keys()):
        lines.append("")
        lines.append(f"## Queue: {queue_name}")
        lines.append("Selected")
        for item in plan["queues"][queue_name]["selected"]:
            lines.append(f"- {item['task_id']} (score={item['score']})")
        if plan["queues"][queue_name]["overflow"]:
            lines.append("Overflow")
            for item in plan["queues"][queue_name]["overflow"]:
                lines.append(f"- {item['task_id']} (score={item['score']})")

    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    return plan
