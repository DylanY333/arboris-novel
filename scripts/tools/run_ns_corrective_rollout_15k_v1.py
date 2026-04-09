#!/usr/bin/env python3
from __future__ import annotations

from rollout_truth_hardening_v1_common import (
    AUDIT_ROOT,
    CUTOVER_PATH,
    HOLD_BOARD_PATH,
    LINEAGE_PATH,
    LOCKED_V5_PATHS,
    ROLLOUT_15K_METRIC_JSON,
    ROLLOUT_15K_METRIC_MD,
    ROLLOUT_PACKET_V2_JSON,
    ROLLOUT_PACKET_V2_MD,
    ROLLOUT_V1_ROOT,
    ROLLOUT_V2_OUTPUTS,
    ROOT,
    UX_PACKET_PATH,
    build_metric_report,
    build_publishability_review_v2,
    build_retention_receipt,
    build_review_packet_v2,
    build_rollout_meta_leak_report,
    build_rollout_repetition_report,
    build_story_artifact_v2,
    build_story_text_v2,
    build_truth_report_v2,
    compute_hashes,
    count_story_characters,
    load_json,
    now_utc,
    parse_story_chapters,
    render_metric_report_md,
    render_packet_md,
    render_publishability_review_md,
    route_beat_chain,
    write_json,
    write_markdown,
)


def _preflight() -> None:
    required = [
        ROLLOUT_V1_ROOT / "story/short_story_output_v5_corrective_rollout_v1.md",
        ROLLOUT_V1_ROOT / "story/mission_story_artifact_v5_corrective_rollout_v1.json",
        ROLLOUT_V1_ROOT / "review/mission_artifact_truth_report_v3.json",
        ROLLOUT_V1_ROOT / "qa/corrective_rollout_summary_v1.json",
        UX_PACKET_PATH,
        HOLD_BOARD_PATH,
        CUTOVER_PATH,
        LINEAGE_PATH,
        ROOT / ".novel_system_authority/ENGINE_AUTHORITY_SENTINEL.json",
        ROOT / ".novel_system_authority/NARRATIVE_AUTHORITY_SENTINEL.json",
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise SystemExit(f"missing_required_inputs:{missing}")


def main() -> int:
    _preflight()

    v5_hashes_before = compute_hashes(LOCKED_V5_PATHS)
    rollout_v1_paths = sorted(path for path in ROLLOUT_V1_ROOT.rglob("*") if path.is_file())
    rollout_v1_hashes_before = compute_hashes(rollout_v1_paths)

    detail_outline = load_json(ROOT / "artifacts/e2e_longform_mission_v5/planning/mission_detail_outline_artifact_v5.json")
    story_text = build_story_text_v2()
    chapters = parse_story_chapters(story_text)
    chapter_map = {chapter["chapter_id"]: chapter["raw"] for chapter in chapters}
    story_artifact = build_story_artifact_v2(detail_outline, story_text)
    metric_report = build_metric_report(story_artifact, story_text)
    leak_report = build_rollout_meta_leak_report(chapter_map)
    repetition_report = build_rollout_repetition_report(chapter_map)
    route_metrics = route_beat_chain(story_text)
    publishability = build_publishability_review_v2(story_artifact, metric_report, leak_report, route_metrics)
    truth_report = build_truth_report_v2(story_artifact, metric_report, leak_report, repetition_report, route_metrics)

    write_markdown(ROLLOUT_V2_OUTPUTS["story_md"], story_text)
    write_json(ROLLOUT_V2_OUTPUTS["story_artifact"], story_artifact)
    write_json(ROLLOUT_V2_OUTPUTS["publishability_review_json"], publishability)
    write_markdown(ROLLOUT_V2_OUTPUTS["publishability_review_md"], render_publishability_review_md(publishability))
    write_json(ROLLOUT_V2_OUTPUTS["truth_report_json"], truth_report)
    write_json(ROLLOUT_V2_OUTPUTS["meta_leak_json"], leak_report)
    write_json(ROLLOUT_V2_OUTPUTS["chapter_repetition_json"], repetition_report)
    write_json(ROLLOUT_15K_METRIC_JSON, metric_report)
    write_markdown(ROLLOUT_15K_METRIC_MD, render_metric_report_md(metric_report))

    packet = build_review_packet_v2(story_artifact, truth_report, metric_report)
    write_json(ROLLOUT_PACKET_V2_JSON, packet)
    write_markdown(ROLLOUT_PACKET_V2_MD, render_packet_md(packet))

    v5_hashes_after = compute_hashes(LOCKED_V5_PATHS)
    rollout_v1_hashes_after = compute_hashes(rollout_v1_paths)
    retention = build_retention_receipt(
        v5_hashes_before,
        v5_hashes_after,
        [
            ROLLOUT_V2_OUTPUTS["story_md"],
            ROLLOUT_V2_OUTPUTS["story_artifact"],
            ROLLOUT_V2_OUTPUTS["publishability_review_json"],
            ROLLOUT_V2_OUTPUTS["publishability_review_md"],
            ROLLOUT_V2_OUTPUTS["truth_report_json"],
            ROLLOUT_V2_OUTPUTS["meta_leak_json"],
            ROLLOUT_V2_OUTPUTS["chapter_repetition_json"],
            ROLLOUT_15K_METRIC_JSON,
            ROLLOUT_15K_METRIC_MD,
            ROLLOUT_PACKET_V2_JSON,
            ROLLOUT_PACKET_V2_MD,
        ],
        [AUDIT_ROOT, ROOT / "artifacts"],
    )
    retention["rollout_v1_no_overwrite_check"] = {
        "passed": rollout_v1_hashes_before == rollout_v1_hashes_after,
        "before": rollout_v1_hashes_before,
        "after": rollout_v1_hashes_after,
    }
    retention["story_character_count"] = count_story_characters(story_text)
    retention["generated_at_utc"] = now_utc()
    write_json(ROLLOUT_V2_OUTPUTS["retention_json"], retention)

    if metric_report["status"] != "PASS":
        print("RESULT=FAIL ns_corrective_rollout_15k_v1 metric_drift")
        return 1
    if packet["narrative_completeness"]["status"] != "PROVEN":
        print("RESULT=FAIL ns_corrective_rollout_15k_v1 narrative_unproven")
        return 1
    if truth_report["final_verdict"] != "PASS":
        print("RESULT=FAIL ns_corrective_rollout_15k_v1 truth_report")
        return 1
    if retention["durable_output_status"] != "PASS":
        print("RESULT=FAIL ns_corrective_rollout_15k_v1 durable_retention")
        return 1
    if retention["no_overwrite_check"]["passed"] is not True:
        print("RESULT=FAIL ns_corrective_rollout_15k_v1 v5_overwrite")
        return 1
    if retention["rollout_v1_no_overwrite_check"]["passed"] is not True:
        print("RESULT=FAIL ns_corrective_rollout_15k_v1 rollout_v1_overwrite")
        return 1

    print(
        "RESULT=PASS ns_corrective_rollout_15k_v1 "
        f"story_json={ROLLOUT_V2_OUTPUTS['story_artifact']} "
        f"packet_json={ROLLOUT_PACKET_V2_JSON}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
