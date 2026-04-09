#!/usr/bin/env python3
from __future__ import annotations

from rollout_truth_hardening_v1_common import (
    CUTOVER_PATH,
    HOLD_BOARD_PATH,
    ROLLOUT_15K_QA_JSON,
    ROLLOUT_PACKET_V2_JSON,
    TRACK_B_FAMILY_ID,
    now_utc,
    read_json,
    release_precedence_summary,
    write_json,
    write_markdown,
)

RECERT_JSON = "/Users/dylanyeh/plane_import/audit/v3/release_truth_recert_v1.json"
RECERT_MD = "/Users/dylanyeh/plane_import/audit/v3/release_truth_recert_v1.md"


def render_md(report: dict) -> str:
    lines = [
        "# Release Truth Recert v1",
        "",
        f"- status: `{report['status']}`",
        f"- release_status: `{report['release_status']}`",
        f"- release_readiness: `{report['release_readiness']}`",
        "",
        "## Checks",
    ]
    for key, value in report["checks"].items():
        lines.append(f"- {key}: `{value}`")
    lines.append("")
    lines.append("## Reason Codes")
    if report["reason_codes"]:
        lines.extend([f"- `{code}`" for code in report["reason_codes"]])
    else:
        lines.append("- none")
    return "\n".join(lines)


def main() -> int:
    packet = read_json(ROLLOUT_PACKET_V2_JSON)
    qa_review = read_json(ROLLOUT_15K_QA_JSON)
    hold_board = read_json(HOLD_BOARD_PATH)
    cutover = read_json(CUTOVER_PATH)

    checks = {
        "packet_governance_pass": packet.get("governance_completeness", {}).get("status") == "PASS",
        "packet_narrative_proven": packet.get("narrative_completeness", {}).get("status") == "PROVEN",
        "qa_review_pass": qa_review.get("status") == "PASS",
        "packet_family_track_b": packet.get("artifact_family_id") == TRACK_B_FAMILY_ID,
        "release_readiness_matches_cutover": packet.get("release_readiness") == cutover.get("release_readiness") == "NO_GO",
        "hold_reason_preserved": hold_board.get("release_hold_truth", {}).get("reason_codes") == ["RH-STAB-001"],
        "qa_hold_reason_preserved": qa_review.get("release_reason_codes") == ["RH-STAB-001"],
    }
    reason_codes = []
    if not checks["packet_governance_pass"]:
        reason_codes.append("NG-RECERT-010")
    if not checks["packet_narrative_proven"]:
        reason_codes.append("NG-RECERT-010")
    if not checks["qa_review_pass"]:
        reason_codes.append("NG-RECERT-010")
    if not checks["packet_family_track_b"]:
        reason_codes.append("NG-RECERT-010")
    if not checks["release_readiness_matches_cutover"]:
        reason_codes.append("NG-RECERT-010")
    if not checks["hold_reason_preserved"] or not checks["qa_hold_reason_preserved"]:
        reason_codes.append("NG-RECERT-011")

    report = {
        "schema": "release_truth_recert_v1",
        "generated_at_utc": now_utc(),
        "status": "PASS" if not reason_codes else "FAIL",
        "reason_codes": sorted(set(reason_codes)),
        "artifact_family_id": packet.get("artifact_family_id"),
        "story_lineage_id": packet.get("story_lineage_id"),
        "release_status": qa_review.get("release_status", "HOLD"),
        "release_readiness": cutover.get("release_readiness"),
        "release_reason_codes": qa_review.get("release_reason_codes", []),
        "checks": checks,
        "release_precedence": release_precedence_summary(HOLD_BOARD_PATH, CUTOVER_PATH),
    }
    write_json(Path(RECERT_JSON), report)
    write_markdown(Path(RECERT_MD), render_md(report))
    if report["status"] != "PASS":
        print(f"RESULT=FAIL ns_release_truth_recert_v1 reason_codes={','.join(report['reason_codes']) or 'none'}")
        return 1
    print(f"RESULT=PASS ns_release_truth_recert_v1 report={RECERT_JSON}")
    return 0


from pathlib import Path

if __name__ == "__main__":
    raise SystemExit(main())
