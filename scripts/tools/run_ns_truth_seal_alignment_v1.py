#!/usr/bin/env python3
from __future__ import annotations

from truth_seal_hardening_v1_common import (
    AUDITED_TASK_IDS,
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
        f"- release_guidance: `{report['release_guidance']}`",
        "",
        "## Release Truth",
        f"- release_hold_status: `{report['release_truth']['release_hold_status']}`",
        f"- release_hold_reason_codes: `{report['release_truth']['release_hold_reason_codes']}`",
        f"- cutover_result: `{report['release_truth']['cutover_result']}`",
        f"- release_readiness: `{report['release_truth']['release_readiness']}`",
        "",
        "| task_id | mechanical_sealed | landing_level | blocker |",
        "| --- | --- | --- | --- |",
    ]
    for row in report["tasks"]:
        lines.append(
            f"| `{row['task_id']}` | `{row['mechanical_sealed']}` | `{row['landing_level']}` | `{row['blocker_note'] or '-'} `|"
        )
    return "\n".join(lines)


def main() -> int:
    evidence_report = read_json(RUNJSON_EVIDENCE_REPORT_JSON)
    tasks = []
    for task_id in AUDITED_TASK_IDS:
        row = load_task_evidence(task_id)
        level, blocker = landing_level(row)
        row["landing_level"] = level
        row["blocker_note"] = blocker
        tasks.append(row)

    mechanical_sealed_count = sum(1 for row in tasks if row["mechanical_sealed"])
    truth_sealed_count = sum(1 for row in tasks if row["landing_level"] == "Implemented")
    mismatch = mechanical_sealed_count != truth_sealed_count

    report = {
        "schema": "truth_seal_alignment_report_v1",
        "generated_at_utc": now_utc(),
        "status": "PASS",
        "mechanical_sealed_count": mechanical_sealed_count,
        "truth_sealed_count": truth_sealed_count,
        "release_guidance": "FAIL_CLOSED" if mismatch else "ALIGNED",
        "release_truth": release_hold_summary(),
        "baseline_evidence_report": str(RUNJSON_EVIDENCE_REPORT_JSON),
        "baseline_evidence_status": evidence_report.get("status"),
        "tasks": tasks,
    }
    write_json(TRUTH_SEAL_ALIGNMENT_JSON, report)
    write_markdown(TRUTH_SEAL_ALIGNMENT_MD, render_md(report))
    print(f"RESULT=PASS ns_truth_seal_alignment_v1 report={TRUTH_SEAL_ALIGNMENT_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
