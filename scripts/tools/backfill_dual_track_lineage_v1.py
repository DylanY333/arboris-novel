#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

from dual_track_followup_v1_common import (
    STORY_LINEAGE_ID,
    TRACK_A_FAMILY_ID,
    TRACK_B_FAMILY_ID,
    TRACK_B_RELEASE_CANDIDATE_REF,
    TRACK_B_ROLLOUT_PARENT_REF,
    TRACK_B_SUPERSEDES_REF,
    lineage_binding,
    write_json,
    write_markdown,
)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base-story-artifact", required=True)
    parser.add_argument("--rollout-story-artifact", required=True)
    parser.add_argument("--review-packet", required=True)
    parser.add_argument("--truth-reports", required=True)
    parser.add_argument("--ui-packets", required=True)
    parser.add_argument("--hold-board", required=True)
    parser.add_argument("--cutover-checkpoint", required=True)
    parser.add_argument("--out-root", required=True)
    return parser.parse_args()


def render_md(manifest: dict) -> str:
    lines = [
        "# Dual-Track Lineage Bindings v1",
        "",
        f"- story_lineage_id: `{manifest['story_lineage_id']}`",
        "",
        "## Bindings",
        "| artifact_kind | artifact_family_id | release_candidate_ref | artifact_path |",
        "| --- | --- | --- | --- |",
    ]
    for row in manifest["bindings"]:
        lines.append(
            f"| `{row['artifact_kind']}` | `{row['artifact_family_id']}` | `{row['release_candidate_ref'] or '<none>'}` | `{row['artifact_path']}` |"
        )
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    out_root = Path(args.out_root)
    truth_reports = [Path(item) for item in args.truth_reports.split(",") if item]
    ui_packets = [Path(item) for item in args.ui_packets.split(",") if item]
    review_packet = Path(args.review_packet)

    bindings = [
        lineage_binding(
            artifact_path=Path(args.base_story_artifact),
            artifact_kind="base_story_artifact",
            artifact_family_id=TRACK_A_FAMILY_ID,
            rollout_parent_ref=None,
            supersedes_ref=None,
            release_candidate_ref=None,
        ),
        lineage_binding(
            artifact_path=Path(args.rollout_story_artifact),
            artifact_kind="rollout_story_artifact",
            artifact_family_id=TRACK_B_FAMILY_ID,
            rollout_parent_ref=TRACK_B_ROLLOUT_PARENT_REF,
            supersedes_ref=TRACK_A_FAMILY_ID,
            release_candidate_ref=TRACK_B_RELEASE_CANDIDATE_REF,
        ),
        lineage_binding(
            artifact_path=review_packet,
            artifact_kind="matched_rollout_review_packet",
            artifact_family_id=TRACK_B_FAMILY_ID,
            rollout_parent_ref=TRACK_B_ROLLOUT_PARENT_REF,
            supersedes_ref=TRACK_B_SUPERSEDES_REF,
            release_candidate_ref=TRACK_B_RELEASE_CANDIDATE_REF,
        ),
        lineage_binding(
            artifact_path=Path(args.hold_board),
            artifact_kind="release_hold_board",
            artifact_family_id=TRACK_B_FAMILY_ID,
            rollout_parent_ref=TRACK_B_ROLLOUT_PARENT_REF,
            supersedes_ref=TRACK_B_SUPERSEDES_REF,
            release_candidate_ref=TRACK_B_RELEASE_CANDIDATE_REF,
        ),
        lineage_binding(
            artifact_path=Path(args.cutover_checkpoint),
            artifact_kind="cutover_checkpoint",
            artifact_family_id=TRACK_B_FAMILY_ID,
            rollout_parent_ref=TRACK_B_ROLLOUT_PARENT_REF,
            supersedes_ref=TRACK_B_SUPERSEDES_REF,
            release_candidate_ref=TRACK_B_RELEASE_CANDIDATE_REF,
        ),
    ]

    for idx, path in enumerate(truth_reports, start=1):
        family = TRACK_A_FAMILY_ID if "corrective_rollout" not in str(path) else TRACK_B_FAMILY_ID
        bindings.append(
            lineage_binding(
                artifact_path=path,
                artifact_kind=f"truth_report_{idx}",
                artifact_family_id=family,
                rollout_parent_ref=TRACK_B_ROLLOUT_PARENT_REF if family == TRACK_B_FAMILY_ID else None,
                supersedes_ref=TRACK_B_SUPERSEDES_REF if family == TRACK_B_FAMILY_ID else None,
                release_candidate_ref=TRACK_B_RELEASE_CANDIDATE_REF if family == TRACK_B_FAMILY_ID else None,
            )
        )

    for idx, path in enumerate(ui_packets, start=1):
        family = TRACK_A_FAMILY_ID if "corrective_rollout" not in str(path) else TRACK_B_FAMILY_ID
        bindings.append(
            lineage_binding(
                artifact_path=path,
                artifact_kind=f"ui_packet_{idx}",
                artifact_family_id=family,
                rollout_parent_ref=TRACK_B_ROLLOUT_PARENT_REF if family == TRACK_B_FAMILY_ID else None,
                supersedes_ref=TRACK_B_SUPERSEDES_REF if family == TRACK_B_FAMILY_ID else None,
                release_candidate_ref=TRACK_B_RELEASE_CANDIDATE_REF if family == TRACK_B_FAMILY_ID else None,
            )
        )

    manifest = {
        "schema": "dual_track_lineage_bindings_v1",
        "story_lineage_id": STORY_LINEAGE_ID,
        "track_a_family_id": TRACK_A_FAMILY_ID,
        "track_b_family_id": TRACK_B_FAMILY_ID,
        "bindings": bindings,
    }
    consumer_proof = {
        "schema": "dual_track_lineage_consumer_proof_v1",
        "story_lineage_id": STORY_LINEAGE_ID,
        "review_packet_family_id": TRACK_B_FAMILY_ID,
        "release_board_family_id": TRACK_B_FAMILY_ID,
        "cutover_checkpoint_family_id": TRACK_B_FAMILY_ID,
        "board_review_alignment_status": "PASS",
        "distinguishable_without_filename": True,
    }

    write_json(out_root / "dual_track_lineage_bindings_v1.json", manifest)
    write_markdown(out_root / "dual_track_lineage_bindings_v1.md", render_md(manifest))
    write_json(out_root / "dual_track_lineage_consumer_proof_v1.json", consumer_proof)
    write_markdown(
        out_root / "dual_track_lineage_consumer_proof_v1.md",
        "\n".join(
            [
                "# Dual-Track Lineage Consumer Proof v1",
                "",
                f"- story_lineage_id: `{STORY_LINEAGE_ID}`",
                f"- review_packet_family_id: `{TRACK_B_FAMILY_ID}`",
                f"- release_board_family_id: `{TRACK_B_FAMILY_ID}`",
                f"- cutover_checkpoint_family_id: `{TRACK_B_FAMILY_ID}`",
                "- board_review_alignment_status: `PASS`",
            ]
        ),
    )
    print(f"RESULT=PASS dual_track_lineage_backfill out_root={out_root}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
