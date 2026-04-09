#!/usr/bin/env python3
from __future__ import annotations

from rollout_truth_hardening_v1_common import (
    ROLLOUT_15K_METRIC_JSON,
    ROLLOUT_15K_QA_JSON,
    ROLLOUT_15K_QA_MD,
    ROLLOUT_PACKET_V2_JSON,
    ROLLOUT_V2_OUTPUTS,
    build_qa_review_v1,
    read_json,
    render_qa_review_md,
    write_json,
    write_markdown,
)


def _preflight() -> None:
    required = [
        ROLLOUT_V2_OUTPUTS["story_md"],
        ROLLOUT_V2_OUTPUTS["story_artifact"],
        ROLLOUT_V2_OUTPUTS["truth_report_json"],
        ROLLOUT_15K_METRIC_JSON,
        ROLLOUT_PACKET_V2_JSON,
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise SystemExit(f"missing_required_inputs:{missing}")


def main() -> int:
    _preflight()

    story_text = ROLLOUT_V2_OUTPUTS["story_md"].read_text(encoding="utf-8")
    story_artifact = read_json(ROLLOUT_V2_OUTPUTS["story_artifact"])
    metric_report = read_json(ROLLOUT_15K_METRIC_JSON)
    packet = read_json(ROLLOUT_PACKET_V2_JSON)

    review = build_qa_review_v1(story_text, story_artifact, metric_report, packet)
    write_json(ROLLOUT_15K_QA_JSON, review)
    write_markdown(ROLLOUT_15K_QA_MD, render_qa_review_md(review))

    if review["status"] != "PASS":
        print(f"RESULT=FAIL ns_rollout_15k_qa_v1 reason_codes={','.join(review['reason_codes']) or 'none'}")
        return 1
    print(f"RESULT=PASS ns_rollout_15k_qa_v1 review={ROLLOUT_15K_QA_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
