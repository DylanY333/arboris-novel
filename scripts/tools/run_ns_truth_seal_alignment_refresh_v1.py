#!/usr/bin/env python3
from __future__ import annotations

from truth_seal_recert_v1_common import (
    HISTORICAL_TASK_IDS,
    RECERT_TASK_IDS,
    RUNJSON_EVIDENCE_REPORT_JSON,
    TRUTH_SEAL_ALIGNMENT_JSON,
    TRUTH_SEAL_ALIGNMENT_MD,
    landing_level,
    load_task_evidence,
    now_utc,
    read_json,
    release_hold_summary,
    write_json,
    write_markdown,
)


def render_md(report: dict) -> str:
    lines = [
        "# Truth-Seal Alignment Report v1",
        "",
        f"- status: `{report['status']}`",
        f"- mechanical_sealed_count: `{report['mechanical_sealed_count']}`",
        f"- truth_sealed_count: `{report['truth_sealed_count']}`",
        f"- historical_truth_sealed_count: `{report['historical_truth_sealed_count']}`",
        f"- release_guidance: `{report['release_guidance']}`",
        "",
        "## Release Truth",
        f"- release_hold_status: `{report['release_truth']['release_hold_status']}`",
        f"- release_hold_reason_codes: `{report['release_truth']['release_hold_reason_codes']}`",
        f"- cutover_result: `{report['release_truth']['cutover_result']}`",
        f"- release_readiness: `{report['release_truth']['release_readiness']}`",
        "",
        "## Historical Tasks",
        "| task_id | mechanical_sealed | landing_level | blocker |",
        "| --- | --- | --- | --- |",
    ]
    for row in report["historical_tasks"]:
        lines.append(
            f"| `{row['task_id']}` | `{row['mechanical_sealed']}` | `{row['landing_level']}` | `{row['blocker_note'] or '-'} `|"
        )
    lines.extend(
        [
            "",
            "## Recert Tasks",
            "| task_id | mechanical_sealed | landing_level | blocker |",
            "| --- | --- | --- | --- |",
        ]
    )
    for row in report["tasks"]:
        lines.append(
            f"| `{row['task_id']}` | `{row['mechanical_sealed']}` | `{row['landing_level']}` | `{row['blocker_note'] or '-'} `|"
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
    evidence_report = read_json(RUNJSON_EVIDENCE_REPORT_JSON)
    historical_tasks = _load_rows(HISTORICAL_TASK_IDS)
    recert_tasks = _load_rows(RECERT_TASK_IDS)

    historical_mechanical = sum(1 for row in historical_tasks if row["mechanical_sealed"])
    historical_truth = sum(1 for row in historical_tasks if row["landing_level"] == "Implemented")
    recert_mechanical = sum(1 for row in recert_tasks if row["mechanical_sealed"])
    recert_truth = sum(1 for row in recert_tasks if row["landing_level"] == "Implemented")

    release_truth = release_hold_summary()
    if recert_mechanical != recert_truth:
        release_guidance = "FAIL_CLOSED"
    elif release_truth["release_readiness"] == "NO_GO":
        release_guidance = "HOLD"
    else:
        release_guidance = "ALIGNED"

    report = {
        "schema": "truth_seal_alignment_report_v1",
        "generated_at_utc": now_utc(),
        "status": "PASS",
        "mechanical_sealed_count": recert_mechanical,
        "truth_sealed_count": recert_truth,
        "historical_mechanical_sealed_count": historical_mechanical,
        "historical_truth_sealed_count": historical_truth,
        "release_guidance": release_guidance,
        "release_truth": release_truth,
        "baseline_evidence_report": str(RUNJSON_EVIDENCE_REPORT_JSON),
        "baseline_evidence_status": evidence_report.get("status"),
        "historical_tasks": historical_tasks,
        "tasks": recert_tasks,
    }
    write_json(TRUTH_SEAL_ALIGNMENT_JSON, report)
    write_markdown(TRUTH_SEAL_ALIGNMENT_MD, render_md(report))
    if recert_truth != len(recert_tasks):
        print("RESULT=FAIL ns_truth_seal_alignment_refresh_v1 recert_truth_seal_incomplete")
        return 1
    print(f"RESULT=PASS ns_truth_seal_alignment_refresh_v1 report={TRUTH_SEAL_ALIGNMENT_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
