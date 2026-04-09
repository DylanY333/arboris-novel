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
        "# ChatGPT Review Packet Rollout Validation v2",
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

    artifact_labels = {row["label"] for row in packet.get("artifact_index", [])}
    rerun_required = checkpoint_rerun_required(cutover)
    checks = [
        {
            "check_id": "schema",
            "status": "PASS" if packet.get("schema") == "chatgpt_review_packet_rollout_v2" else "FAIL",
            "detail": f"schema={packet.get('schema')}",
            "reason_code": "NG-REVIEWPACK-010",
        },
        {
            "check_id": "artifact_family",
            "status": "PASS" if packet.get("artifact_family_id") == TRACK_B_FAMILY_ID else "FAIL",
            "detail": f"artifact_family_id={packet.get('artifact_family_id')}",
            "reason_code": "NG-REVIEWPACK-011",
        },
        {
            "check_id": "governance_status",
            "status": "PASS" if packet.get("governance_completeness", {}).get("status") == "PASS" else "FAIL",
            "detail": f"governance_status={packet.get('governance_completeness', {}).get('status')}",
            "reason_code": "NG-REVIEWPACK-012",
        },
        {
            "check_id": "qa_status_true",
            "status": "PASS" if packet.get("governance_completeness", {}).get("checks", {}).get("qa_status") is True else "FAIL",
            "detail": f"qa_status={packet.get('governance_completeness', {}).get('checks', {}).get('qa_status')}",
            "reason_code": "NG-REVIEWPACK-010",
        },
        {
            "check_id": "narrative_status",
            "status": "PASS" if packet.get("narrative_completeness", {}).get("status") == "PROVEN" else "FAIL",
            "detail": f"narrative_status={packet.get('narrative_completeness', {}).get('status')}",
            "reason_code": "NG-REVIEWPACK-012",
        },
        {
            "check_id": "qa_artifact_indexed",
            "status": "PASS" if "rollout_15k_qa_review_v1" in artifact_labels else "FAIL",
            "detail": "artifact_index contains rollout_15k_qa_review_v1",
            "reason_code": "NG-REVIEWPACK-011",
        },
        {
            "check_id": "release_readiness_matches_governance",
            "status": "PASS"
            if packet.get("release_readiness") == (cutover.get("release_readiness") or hold_board.get("release_readiness"))
            else "FAIL",
            "detail": f"packet_release_readiness={packet.get('release_readiness')}",
            "reason_code": "NG-REVIEWPACK-012",
        },
        {
            "check_id": "freshness_statement",
            "status": "PASS"
            if packet.get("freshness_statement", {}).get("checkpoint_rerun_required") == rerun_required
            else "FAIL",
            "detail": f"checkpoint_rerun_required={packet.get('freshness_statement', {}).get('checkpoint_rerun_required')}",
            "reason_code": "NG-REVIEWPACK-012",
        },
    ]
    reason_codes = sorted({row["reason_code"] for row in checks if row["status"] == "FAIL"})
    report = {
        "schema": "chatgpt_review_packet_rollout_v2_validation",
        "status": "PASS" if not reason_codes else "FAIL",
        "reason_codes": reason_codes,
        "checks": checks,
    }
    write_json(Path(args.out_json), report)
    write_markdown(Path(args.out_md), render_md(report))
    if report["status"] != "PASS":
        print(f"RESULT=FAIL chatgpt_review_packet_rollout_v2_validation reason_codes={','.join(reason_codes) or 'none'}")
        return 1
    print(f"RESULT=PASS chatgpt_review_packet_rollout_v2_validation report={args.out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
