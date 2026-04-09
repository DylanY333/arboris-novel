#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from dual_track_followup_v1_common import (
    TRACK_B_FAMILY_ID,
    checkpoint_rerun_required,
    read_json,
    write_json,
    write_markdown,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--packet-json", required=True)
    parser.add_argument("--hold-board", required=True)
    parser.add_argument("--cutover-checkpoint", required=True)
    parser.add_argument("--out-json", required=True)
    parser.add_argument("--out-md", required=True)
    return parser.parse_args()


def render_md(report: dict) -> str:
    lines = [
        "# ChatGPT Review Packet Rollout Validation v1",
        "",
        f"- status: `{report['status']}`",
        f"- reason_codes: `{', '.join(report['reason_codes']) or 'none'}`",
        "",
    ]
    for row in report["checks"]:
        lines.append(f"- {row['check_id']}: `{row['status']}` / {row['detail']}")
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    packet_path = Path(args.packet_json)
    hold_board_path = Path(args.hold_board)
    cutover_path = Path(args.cutover_checkpoint)

    packet = read_json(packet_path)
    hold_board = read_json(hold_board_path)
    cutover = read_json(cutover_path)

    artifact_paths = [row["path"] for row in packet.get("artifact_index", [])]
    has_base_story_path = any(
        "/artifacts/e2e_longform_mission_v5/" in path and "_corrective_rollout_v1" not in path
        for path in artifact_paths
    )
    rerun_required = checkpoint_rerun_required(cutover)
    checks = [
        {
            "check_id": "schema",
            "status": "PASS" if packet.get("schema") == "chatgpt_review_packet_rollout_v1" else "FAIL",
            "detail": f"schema={packet.get('schema')}",
            "reason_code": "NG-REVIEWPACK-001",
        },
        {
            "check_id": "artifact_family",
            "status": "PASS" if packet.get("artifact_family_id") == TRACK_B_FAMILY_ID else "FAIL",
            "detail": f"artifact_family_id={packet.get('artifact_family_id')}",
            "reason_code": "NG-REVIEWPACK-002",
        },
        {
            "check_id": "track_b_verdict",
            "status": "PASS" if packet.get("track_b_verdict") == "HOLD" else "FAIL",
            "detail": f"track_b_verdict={packet.get('track_b_verdict')}",
            "reason_code": "NG-REVIEWPACK-003",
        },
        {
            "check_id": "rollout_family_only",
            "status": "PASS" if not has_base_story_path else "FAIL",
            "detail": "base-family release artifact paths are excluded",
            "reason_code": "NG-REVIEWPACK-004",
        },
        {
            "check_id": "governance_completeness_present",
            "status": "PASS" if "governance_completeness" in packet else "FAIL",
            "detail": f"governance_status={packet.get('governance_completeness', {}).get('status')}",
            "reason_code": "NG-REVIEWPACK-005",
        },
        {
            "check_id": "narrative_completeness_present",
            "status": "PASS" if "narrative_completeness" in packet else "FAIL",
            "detail": f"narrative_status={packet.get('narrative_completeness', {}).get('status')}",
            "reason_code": "NG-REVIEWPACK-006",
        },
        {
            "check_id": "precedence_paths_match",
            "status": "PASS"
            if packet.get("release_precedence", {}).get("current_authority", {}).get("path") == str(cutover_path)
            and packet.get("release_precedence", {}).get("secondary_authority", {}).get("path") == str(hold_board_path)
            else "FAIL",
            "detail": "packet precedence appendix matches live governance inputs",
            "reason_code": "NG-REVIEWPACK-007",
        },
        {
            "check_id": "freshness_statement",
            "status": "PASS"
            if packet.get("freshness_statement", {}).get("checkpoint_rerun_required") == rerun_required
            else "FAIL",
            "detail": f"checkpoint_rerun_required={packet.get('freshness_statement', {}).get('checkpoint_rerun_required')}",
            "reason_code": "NG-REVIEWPACK-008",
        },
        {
            "check_id": "release_readiness_matches_governance",
            "status": "PASS"
            if packet.get("release_readiness") == (cutover.get("release_readiness") or hold_board.get("release_readiness"))
            else "FAIL",
            "detail": f"packet_release_readiness={packet.get('release_readiness')}",
            "reason_code": "NG-REVIEWPACK-009",
        },
    ]

    reason_codes = [row["reason_code"] for row in checks if row["status"] == "FAIL"]
    report = {
        "schema": "chatgpt_review_packet_rollout_v1_validation",
        "status": "PASS" if not reason_codes else "FAIL",
        "reason_codes": reason_codes,
        "checks": checks,
    }
    write_json(Path(args.out_json), report)
    write_markdown(Path(args.out_md), render_md(report))
    if report["status"] != "PASS":
        print(f"RESULT=FAIL chatgpt_review_packet_rollout_v1_validation reason_codes={','.join(reason_codes)}")
        return 1
    print(f"RESULT=PASS chatgpt_review_packet_rollout_v1_validation report={args.out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

