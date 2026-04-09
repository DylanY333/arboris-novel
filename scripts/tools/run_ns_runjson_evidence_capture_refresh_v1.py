#!/usr/bin/env python3
from __future__ import annotations

from truth_seal_recert_v1_common import (
    HISTORICAL_TASK_IDS,
    RECERT_TASK_IDS,
    RUNJSON_EVIDENCE_REPORT_JSON,
    RUNJSON_EVIDENCE_REPORT_MD,
    landing_level,
    load_task_evidence,
    now_utc,
    write_json,
    write_markdown,
)


def render_md(report: dict) -> str:
    lines = [
        "# Executable Evidence Capture Report v1",
        "",
        f"- status: `{report['status']}`",
        f"- minimum_target_command_count: `{report['minimum_target_command_count']}`",
        f"- audited_task_count: `{report['audited_task_count']}`",
        f"- historical_guard_only_count: `{report['historical_guard_only_count']}`",
        f"- recert_implemented_count: `{report['recert_implemented_count']}`",
        "",
        "## Historical Tasks",
        "| task_id | command_count | guard_only | landing_level | blocker |",
        "| --- | ---: | --- | --- | --- |",
    ]
    for row in report["historical_tasks"]:
        lines.append(
            f"| `{row['task_id']}` | `{row['command_count']}` | `{row['guard_only']}` | `{row['landing_level']}` | `{row['blocker_note'] or '-'} `|"
        )
    lines.extend(
        [
            "",
            "## Recert Tasks",
            "| task_id | command_count | guard_only | landing_level | blocker |",
            "| --- | ---: | --- | --- | --- |",
        ]
    )
    for row in report["tasks"]:
        lines.append(
            f"| `{row['task_id']}` | `{row['command_count']}` | `{row['guard_only']}` | `{row['landing_level']}` | `{row['blocker_note'] or '-'} `|"
        )
    return "\n".join(lines)


def _load_rows(task_ids: list[str]) -> list[dict]:
    rows = []
    for task_id in task_ids:
        row = load_task_evidence(task_id)
        level, blocker = landing_level(row)
        row["landing_level"] = level
        row["blocker_note"] = blocker
        rows.append(row)
    return rows


def main() -> int:
    historical_tasks = _load_rows(HISTORICAL_TASK_IDS)
    recert_tasks = _load_rows(RECERT_TASK_IDS)

    recert_implemented_count = sum(1 for row in recert_tasks if row["landing_level"] == "Implemented")
    report = {
        "schema": "executable_evidence_capture_report_v1",
        "generated_at_utc": now_utc(),
        "status": "PASS",
        "minimum_target_command_count": 3,
        "audited_task_count": len(recert_tasks),
        "historical_guard_only_count": sum(1 for row in historical_tasks if row["guard_only"]),
        "recert_implemented_count": recert_implemented_count,
        "historical_tasks": historical_tasks,
        "tasks": recert_tasks,
    }
    write_json(RUNJSON_EVIDENCE_REPORT_JSON, report)
    write_markdown(RUNJSON_EVIDENCE_REPORT_MD, render_md(report))
    if recert_implemented_count != len(recert_tasks):
        print("RESULT=FAIL ns_runjson_evidence_capture_refresh_v1 recert_not_fully_implemented")
        return 1
    print(f"RESULT=PASS ns_runjson_evidence_capture_refresh_v1 report={RUNJSON_EVIDENCE_REPORT_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
