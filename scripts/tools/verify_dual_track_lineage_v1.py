#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from dual_track_followup_v1_common import (
    STORY_LINEAGE_ID,
    TRACK_A_FAMILY_ID,
    TRACK_B_FAMILY_ID,
    TRACK_B_RELEASE_CANDIDATE_REF,
    read_json,
    write_json,
    write_markdown,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-root", required=True)
    parser.add_argument("--rollout-root", required=True)
    parser.add_argument("--hold-board", required=True)
    parser.add_argument("--cutover-checkpoint", required=True)
    parser.add_argument("--out-json", required=True)
    parser.add_argument("--out-md", required=True)
    parser.add_argument("--lineage-root", default="/Users/dylanyeh/plane_import/audit/v3/dual_track_lineage_v1")
    return parser.parse_args()


def render_md(report: dict) -> str:
    lines = [
        "# Dual-Track Lineage Verification v1",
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
    lineage_root = Path(args.lineage_root)
    manifest = read_json(lineage_root / "dual_track_lineage_bindings_v1.json")
    proof = read_json(lineage_root / "dual_track_lineage_consumer_proof_v1.json")
    bindings = {row["artifact_path"]: row for row in manifest["bindings"]}

    rollout_review_packet = "/Users/dylanyeh/plane_import/audit/v3/chatgpt_review_packet_rollout_v1.json"
    checks = [
        {
            "check_id": "story_lineage_id",
            "status": "PASS" if manifest.get("story_lineage_id") == STORY_LINEAGE_ID else "FAIL",
            "detail": f"story_lineage_id={manifest.get('story_lineage_id')}",
            "reason_code": "NG-LINEAGE-001",
        },
        {
            "check_id": "base_story_family",
            "status": "PASS"
            if bindings.get(f"{args.base_root}/story/mission_story_artifact_v5.json", {}).get("artifact_family_id") == TRACK_A_FAMILY_ID
            else "FAIL",
            "detail": "base story resolves to Track A family",
            "reason_code": "NG-LINEAGE-002",
        },
        {
            "check_id": "rollout_story_family",
            "status": "PASS"
            if bindings.get(f"{args.rollout_root}/story/mission_story_artifact_v5_corrective_rollout_v1.json", {}).get("artifact_family_id") == TRACK_B_FAMILY_ID
            else "FAIL",
            "detail": "rollout story resolves to Track B family",
            "reason_code": "NG-LINEAGE-003",
        },
        {
            "check_id": "matched_review_packet_family",
            "status": "PASS"
            if bindings.get(rollout_review_packet, {}).get("artifact_family_id") == TRACK_B_FAMILY_ID
            else "FAIL",
            "detail": "matched rollout review packet resolves to Track B family",
            "reason_code": "NG-LINEAGE-004",
        },
        {
            "check_id": "board_review_alignment",
            "status": "PASS" if proof.get("board_review_alignment_status") == "PASS" else "FAIL",
            "detail": f"board_review_alignment_status={proof.get('board_review_alignment_status')}",
            "reason_code": "NG-LINEAGE-005",
        },
        {
            "check_id": "release_candidate_ref",
            "status": "PASS"
            if bindings.get(rollout_review_packet, {}).get("release_candidate_ref") == TRACK_B_RELEASE_CANDIDATE_REF
            else "FAIL",
            "detail": "matched rollout review packet has release_candidate_ref",
            "reason_code": "NG-LINEAGE-006",
        },
        {
            "check_id": "hold_board_binding",
            "status": "PASS"
            if bindings.get(args.hold_board, {}).get("artifact_family_id") == TRACK_B_FAMILY_ID
            else "FAIL",
            "detail": "release hold board resolves to Track B family",
            "reason_code": "NG-LINEAGE-007",
        },
        {
            "check_id": "cutover_binding",
            "status": "PASS"
            if bindings.get(args.cutover_checkpoint, {}).get("artifact_family_id") == TRACK_B_FAMILY_ID
            else "FAIL",
            "detail": "cutover checkpoint resolves to Track B family",
            "reason_code": "NG-LINEAGE-008",
        },
    ]

    reason_codes = [row["reason_code"] for row in checks if row["status"] == "FAIL"]
    report = {
        "schema": "dual_track_lineage_verification_v1",
        "status": "PASS" if not reason_codes else "FAIL",
        "reason_codes": reason_codes,
        "checks": checks,
        "lineage_root": str(lineage_root),
        "story_lineage_id": manifest.get("story_lineage_id"),
    }
    write_json(Path(args.out_json), report)
    write_markdown(Path(args.out_md), render_md(report))
    if report["status"] != "PASS":
        print(f"RESULT=FAIL dual_track_lineage_verification reason_codes={','.join(reason_codes)}")
        return 1
    print(f"RESULT=PASS dual_track_lineage_verification report={args.out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

