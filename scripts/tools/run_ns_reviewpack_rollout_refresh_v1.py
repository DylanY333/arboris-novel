#!/usr/bin/env python3
from __future__ import annotations

from rollout_truth_hardening_v1_common import (
    CUTOVER_PATH,
    HOLD_BOARD_PATH,
    ROLLOUT_15K_METRIC_JSON,
    ROLLOUT_15K_QA_JSON,
    ROLLOUT_PACKET_V2_JSON,
    ROLLOUT_PACKET_V2_MD,
    ROLLOUT_V2_OUTPUTS,
    UX_PACKET_PATH,
    build_review_packet_v2,
    read_json,
    render_packet_md,
    write_json,
    write_markdown,
)


def _preflight() -> None:
    required = [
        ROLLOUT_V2_OUTPUTS["story_artifact"],
        ROLLOUT_V2_OUTPUTS["truth_report_json"],
        ROLLOUT_15K_METRIC_JSON,
        ROLLOUT_15K_QA_JSON,
        UX_PACKET_PATH,
        HOLD_BOARD_PATH,
        CUTOVER_PATH,
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise SystemExit(f"missing_required_inputs:{missing}")


def main() -> int:
    _preflight()
    story_artifact = read_json(ROLLOUT_V2_OUTPUTS["story_artifact"])
    truth_report = read_json(ROLLOUT_V2_OUTPUTS["truth_report_json"])
    metric_report = read_json(ROLLOUT_15K_METRIC_JSON)
    packet = build_review_packet_v2(story_artifact, truth_report, metric_report)
    write_json(ROLLOUT_PACKET_V2_JSON, packet)
    write_markdown(ROLLOUT_PACKET_V2_MD, render_packet_md(packet))
    if packet["governance_completeness"]["status"] != "PASS":
        print("RESULT=FAIL ns_reviewpack_rollout_refresh_v1 governance_not_pass")
        return 1
    if packet["narrative_completeness"]["status"] != "PROVEN":
        print("RESULT=FAIL ns_reviewpack_rollout_refresh_v1 narrative_not_proven")
        return 1
    print(f"RESULT=PASS ns_reviewpack_rollout_refresh_v1 packet={ROLLOUT_PACKET_V2_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
