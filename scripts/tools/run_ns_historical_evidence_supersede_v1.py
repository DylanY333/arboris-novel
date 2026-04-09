#!/usr/bin/env python3
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

AUDIT_ROOT = Path("/Users/dylanyeh/plane_import/audit/v3")
EXECUTABLE_REPORT = AUDIT_ROOT / "executable_evidence_capture_report_v1.json"
TRUTH_SEAL_REPORT = AUDIT_ROOT / "truth_seal_alignment_report_v1.json"
OUT_JSON = AUDIT_ROOT / "historical_evidence_supersede_report_v1.json"
OUT_MD = AUDIT_ROOT / "historical_evidence_supersede_matrix_v1.md"

MAPPINGS = [
    (
        "NS-CORRECTIVE-ROLLOUT-15K-001-IMPL-v1",
        "NS-CORRECTIVE-ROLLOUT-15K-001-RECERT-v1",
    ),
    (
        "QA-NS-ROLLOUT-15K-001-IMPL-v1",
        "QA-NS-ROLLOUT-15K-001-RECERT-v1",
    ),
    (
        "NS-REVIEWPACK-ROLLOUT-REFRESH-001-IMPL-v1",
        "NS-REVIEWPACK-ROLLOUT-REFRESH-001-RECERT-v1",
    ),
    (
        "QA-NS-RELEASE-TRUTH-RECERT-001-IMPL-v1",
        "QA-NS-RELEASE-TRUTH-RECERT-001-RECERT-v1",
    ),
]


def now_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text())


def write_json(path: Path, payload: dict) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")


def write_markdown(path: Path, text: str) -> None:
    path.write_text(text + "\n")


def run_command_count(task_id: str) -> int:
    run_path = AUDIT_ROOT / task_id / f"{task_id}_run.json"
    run_data = read_json(run_path)
    return len(run_data.get("commands", []))


def build_index(rows: list[dict]) -> dict[str, dict]:
    return {row["task_id"]: row for row in rows}


def render_markdown(report: dict) -> str:
    lines = [
        "# Historical Evidence Supersede Matrix v1",
        "",
        f"- status: `{report['status']}`",
        f"- historical_guard_only_count: `{report['historical_guard_only_count']}`",
        f"- recert_truth_sealed_count: `{report['recert_truth_sealed_count']}`",
        f"- release_guidance: `{report['release_guidance']}`",
        "",
        "| historical_task_id | recert_task_id | historical_command_count | recert_command_count | historical_guard_only | recert_landing_level | recert_truth_level | supersede_status | archival_only | release_primary |",
        "| --- | --- | ---: | ---: | --- | --- | --- | --- | --- | --- |",
    ]
    for row in report["mappings"]:
        lines.append(
            f"| `{row['historical_task_id']}` | `{row['recert_task_id']}` | `{row['historical_command_count']}` | `{row['recert_command_count']}` | `{row['historical_guard_only']}` | `{row['recert_landing_level']}` | `{row['recert_truth_level']}` | `{row['supersede_status']}` | `{row['archival_only']}` | `{row['release_primary']}` |"
        )
    lines.extend(
        [
            "",
            "## Rule",
            "- historical guard-only bundles remain auditable but are `archival_only=true`.",
            "- recert bundles are the only `release_primary=true` replacements for this chain.",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    executable_report = read_json(EXECUTABLE_REPORT)
    truth_report = read_json(TRUTH_SEAL_REPORT)

    historical_exec = build_index(executable_report.get("historical_tasks", []))
    recert_exec = build_index(executable_report.get("tasks", []))
    historical_truth = build_index(truth_report.get("historical_tasks", []))
    recert_truth = build_index(truth_report.get("tasks", []))

    mappings = []
    for historical_task_id, recert_task_id in MAPPINGS:
        historical_exec_row = historical_exec[historical_task_id]
        recert_exec_row = recert_exec[recert_task_id]
        historical_truth_row = historical_truth[historical_task_id]
        recert_truth_row = recert_truth[recert_task_id]

        historical_command_count = run_command_count(historical_task_id)
        recert_command_count = run_command_count(recert_task_id)
        supersede_ok = (
            historical_exec_row.get("guard_only") is True
            and historical_exec_row.get("landing_level") != "Implemented"
            and historical_truth_row.get("landing_level") != "Implemented"
            and recert_exec_row.get("landing_level") == "Implemented"
            and recert_truth_row.get("landing_level") == "Implemented"
            and historical_command_count <= 1
            and recert_command_count >= 3
        )
        mappings.append(
            {
                "historical_task_id": historical_task_id,
                "recert_task_id": recert_task_id,
                "historical_command_count": historical_command_count,
                "recert_command_count": recert_command_count,
                "historical_guard_only": historical_exec_row.get("guard_only"),
                "historical_landing_level": historical_exec_row.get("landing_level"),
                "historical_truth_level": historical_truth_row.get("landing_level"),
                "recert_guard_only": recert_exec_row.get("guard_only"),
                "recert_landing_level": recert_exec_row.get("landing_level"),
                "recert_truth_level": recert_truth_row.get("landing_level"),
                "supersedes": historical_task_id,
                "superseded_by": recert_task_id,
                "archival_only": True,
                "release_primary": True,
                "supersede_status": "PASS" if supersede_ok else "FAIL",
            }
        )

    report = {
        "schema": "historical_evidence_supersede_report_v1",
        "generated_at_utc": now_utc(),
        "status": "PASS" if all(row["supersede_status"] == "PASS" for row in mappings) else "FAIL",
        "historical_guard_only_count": executable_report.get("historical_guard_only_count"),
        "recert_implemented_count": executable_report.get("recert_implemented_count"),
        "recert_truth_sealed_count": truth_report.get("truth_sealed_count"),
        "historical_truth_sealed_count": truth_report.get("historical_truth_sealed_count"),
        "release_guidance": truth_report.get("release_guidance"),
        "source_reports": {
            "executable_evidence_capture_report": str(EXECUTABLE_REPORT),
            "truth_seal_alignment_report": str(TRUTH_SEAL_REPORT),
        },
        "mappings": mappings,
    }

    write_json(OUT_JSON, report)
    write_markdown(OUT_MD, render_markdown(report))
    if report["status"] != "PASS":
        print("RESULT=FAIL ns_historical_evidence_supersede_v1 supersede_mapping_incomplete")
        return 1
    print(f"RESULT=PASS ns_historical_evidence_supersede_v1 report={OUT_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
