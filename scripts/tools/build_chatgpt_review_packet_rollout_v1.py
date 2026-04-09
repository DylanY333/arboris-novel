#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from dual_track_followup_v1_common import (
    TRACK_B_FAMILY_ID,
    TRACK_B_RELEASE_CANDIDATE_REF,
    TRACK_B_ROLLOUT_PARENT_REF,
    TRACK_B_SUPERSEDES_REF,
    artifact_record,
    governance_completeness,
    narrative_completeness,
    now_utc,
    packet_freshness_statement,
    packet_release_readiness,
    read_json,
    release_precedence_summary,
    story_heading_count,
    story_character_count,
    write_json,
    write_markdown,
    STORY_LINEAGE_ID,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rollout-root", required=True)
    parser.add_argument("--ux-packet", required=True)
    parser.add_argument("--hold-board", required=True)
    parser.add_argument("--cutover-checkpoint", required=True)
    parser.add_argument("--out-json", required=True)
    parser.add_argument("--out-md", required=True)
    return parser.parse_args()


def render_packet_md(packet: dict) -> str:
    lines = [
        "# ChatGPT Review Packet Rollout v1",
        "",
        "## A. Packet Scope",
        "- This packet indexes the corrective rollout family only as the current release-candidate chain.",
        "- It does not reuse base `mission_v5` story/review/UI as release-candidate evidence.",
        "",
        "## B. Track Verdict",
        f"- Track B verdict: `{packet['track_b_verdict']}`",
        f"- release_readiness: `{packet['release_readiness']}`",
        "",
        "## C. Identity",
        f"- story_lineage_id: `{packet['story_lineage_id']}`",
        f"- artifact_family_id: `{packet['artifact_family_id']}`",
        f"- rollout_parent_ref: `{packet['rollout_parent_ref']}`",
        f"- supersedes_ref: `{packet['supersedes_ref']}`",
        f"- release_candidate_ref: `{packet['release_candidate_ref']}`",
        "",
        "## D. Governance Completeness",
        f"- status: `{packet['governance_completeness']['status']}`",
        *[f"- {name}: `{status}`" for name, status in packet["governance_completeness"]["checks"].items()],
        "",
        "## E. Narrative Completeness",
        f"- status: `{packet['narrative_completeness']['status']}`",
        f"- declared_word_count: `{packet['narrative_completeness']['declared_word_count']}`",
        f"- chapter_count: `{packet['narrative_completeness']['chapter_count']}`",
        f"- chapter_heading_count: `{packet['narrative_completeness']['chapter_heading_count']}`",
        f"- story_character_count: `{packet['narrative_completeness']['story_character_count']}`",
        *[f"- reason: `{reason}`" for reason in packet["narrative_completeness"]["reasons"]],
        "",
        "## F. Release Precedence",
        f"- rule: `{packet['release_precedence']['rule']}`",
        f"- current_authority: `{packet['release_precedence']['current_authority']['path']}`",
        f"- secondary_authority: `{packet['release_precedence']['secondary_authority']['path']}`",
        "",
        "## G. Freshness Statement",
        f"- freshness_status: `{packet['freshness_statement']['freshness_status']}`",
        f"- checkpoint_rerun_required: `{packet['freshness_statement']['checkpoint_rerun_required']}`",
        f"- earliest_possible_pass_taipei: `{packet['freshness_statement']['earliest_possible_pass_taipei']}`",
        "",
        "## H. Artifact Index",
    ]
    for row in packet["artifact_index"]:
        lines.append(f"- `{row['label']}` -> `{row['path']}` sha256=`{row['sha256']}`")
    lines.extend(
        [
            "",
            "## I. Review Questions",
            "- Does the rollout family have governance completeness without borrowing Track A release evidence?",
            "- Is narrative completeness still unproven because of deliverable metric drift?",
            "- Do hold board and cutover checkpoint remain the highest-precedence release truth?",
        ]
    )
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    rollout_root = Path(args.rollout_root)
    ux_packet_path = Path(args.ux_packet)
    hold_board_path = Path(args.hold_board)
    cutover_path = Path(args.cutover_checkpoint)
    out_json = Path(args.out_json)
    out_md = Path(args.out_md)

    story_md_path = rollout_root / "story/short_story_output_v5_corrective_rollout_v1.md"
    story_artifact_path = rollout_root / "story/mission_story_artifact_v5_corrective_rollout_v1.json"
    publishability_path = rollout_root / "review/mission_publishability_review_v5_corrective_rollout_v1.json"
    truth_path = rollout_root / "review/mission_artifact_truth_report_v3.json"
    qa_review_path = rollout_root / "qa/corrective_rollout_review_v1.json"
    qa_summary_path = rollout_root / "qa/corrective_rollout_summary_v1.json"

    story_artifact = read_json(story_artifact_path)
    truth_report = read_json(truth_path)
    qa_review = read_json(qa_review_path)
    ux_packet = read_json(ux_packet_path)
    hold_board = read_json(hold_board_path)
    cutover = read_json(cutover_path)
    story_markdown = story_md_path.read_text(encoding="utf-8")

    packet = {
        "schema": "chatgpt_review_packet_rollout_v1",
        "generated_at_utc": now_utc(),
        "track_b_verdict": "HOLD",
        "story_lineage_id": STORY_LINEAGE_ID,
        "artifact_family_id": TRACK_B_FAMILY_ID,
        "rollout_parent_ref": TRACK_B_ROLLOUT_PARENT_REF,
        "supersedes_ref": TRACK_B_SUPERSEDES_REF,
        "release_candidate_ref": TRACK_B_RELEASE_CANDIDATE_REF,
        "engine_profile": {
            "engine_id": story_artifact["engine_id"],
            "engine_version": story_artifact["engine_version"],
            "selected_branch_id": story_artifact["selected_branch_id"],
            "voice_registry_version": story_artifact["voice_registry_version"],
        },
        "release_readiness": packet_release_readiness(hold_board, cutover),
        "governance_completeness": governance_completeness(truth_report, qa_review, ux_packet, hold_board, cutover),
        "narrative_completeness": narrative_completeness(story_artifact, story_markdown),
        "release_precedence": release_precedence_summary(hold_board_path, cutover_path),
        "freshness_statement": packet_freshness_statement(cutover, hold_board),
        "artifact_index": [
            artifact_record("rollout_story_markdown", story_md_path),
            artifact_record("rollout_story_artifact", story_artifact_path),
            artifact_record("rollout_publishability_review", publishability_path),
            artifact_record("rollout_truth_report", truth_path),
            artifact_record("rollout_qa_review", qa_review_path),
            artifact_record("rollout_qa_summary", qa_summary_path),
            artifact_record("rollout_ux_packet", ux_packet_path),
            artifact_record("release_hold_board", hold_board_path),
            artifact_record("cutover_checkpoint", cutover_path),
        ],
        "release_candidate_chain_only": True,
        "story_metrics": {
            "chapter_count": story_artifact["chapter_count"],
            "chapter_heading_count": story_heading_count(story_markdown),
            "story_character_count": story_character_count(story_markdown),
            "declared_word_count": story_artifact["word_count"],
        },
    }

    write_json(out_json, packet)
    write_markdown(out_md, render_packet_md(packet))
    print(f"RESULT=PASS chatgpt_review_packet_rollout_v1 packet={out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

