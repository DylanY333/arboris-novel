#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path

from combined_corrective_rollout_v1_common import (
    BOARD_JSON_PATH,
    BOARD_MD_PATH,
    ROLLOUT_NARRATIVE_OUTPUTS,
    ROLLOUT_OUTPUTS,
    ROLLOUT_QA_OUTPUTS,
    count_dialogue_metrics,
    load_json,
    now_utc,
    parse_story_chapters,
    reader_pull_score,
    render_board,
    render_qa_report,
    route_beat_chain,
    similarity,
    voice_separation_score,
    write_json,
    write_markdown,
    load_voice_registry,
)


def _threshold(threshold_id: str, passed: bool, detail: str, reason_code: str | None = None) -> dict:
    row = {"threshold_id": threshold_id, "status": "PASS" if passed else "FAIL", "detail": detail}
    if reason_code and not passed:
        row["reason_code"] = reason_code
    return row


def main() -> int:
    story_text = ROLLOUT_OUTPUTS["story_md"].read_text()
    story = load_json(ROLLOUT_OUTPUTS["story_artifact"])
    truth = load_json(ROLLOUT_OUTPUTS["truth_report_json"])
    summary = load_json(ROLLOUT_OUTPUTS["summary_json"])
    narrative = load_json(ROLLOUT_NARRATIVE_OUTPUTS["json"])
    voice_registry = load_voice_registry()

    chapters = parse_story_chapters(story_text)
    openings = [chapter["paragraphs"][0] for chapter in chapters if chapter["paragraphs"]]
    middles = [chapter["paragraphs"][2] for chapter in chapters if len(chapter["paragraphs"]) > 2]
    endings = [chapter["paragraphs"][-1] for chapter in chapters if chapter["paragraphs"]]
    opening_max = 0.0
    middle_max = 0.0
    ending_max = 0.0
    for idx in range(len(chapters)):
        for jdx in range(idx + 1, len(chapters)):
            opening_max = max(opening_max, similarity(openings[idx], openings[jdx]))
            middle_max = max(middle_max, similarity(middles[idx], middles[jdx]))
            ending_max = max(ending_max, similarity(endings[idx], endings[jdx]))

    route_metrics = route_beat_chain(story_text)
    voice_metrics = voice_separation_score(voice_registry, {chapter["chapter_id"]: chapter["raw"] for chapter in chapters})
    reader_metrics = reader_pull_score({chapter["chapter_id"]: chapter["raw"] for chapter in chapters})
    per_chapter_metrics = {chapter["chapter_id"]: count_dialogue_metrics(chapter["raw"]) for chapter in chapters}

    threshold_results = [
        _threshold("chapter_count == 15", story["chapter_count"] == 15, f"chapter_count={story['chapter_count']}", "NG-ROLLOUT-006"),
        _threshold("meta_leak_count == 0", summary["meta_leak_count"] == 0, f"meta_leak_count={summary['meta_leak_count']}", "NG-ROLLOUT-001"),
        _threshold("opening_skeleton_similarity_max < 0.72", opening_max < 0.72, f"opening_skeleton_similarity_max={opening_max:.4f}", "NG-ROLLOUT-002"),
        _threshold("mid_body_skeleton_similarity_max < 0.72", middle_max < 0.72, f"mid_body_skeleton_similarity_max={middle_max:.4f}", "NG-ROLLOUT-002"),
        _threshold("ending_pattern_similarity_max < 0.72", ending_max < 0.72, f"ending_pattern_similarity_max={ending_max:.4f}", "NG-ROLLOUT-002"),
        _threshold("route_beat_realization_score == 1.0", route_metrics["route_beat_realization_score"] == 1.0, f"route_beat_realization_score={route_metrics['route_beat_realization_score']}", "NG-ROLLOUT-003"),
        _threshold("voice_separation_score >= 0.70", voice_metrics["voice_separation_score"] >= 0.70, f"voice_separation_score={voice_metrics['voice_separation_score']}", "NG-ROLLOUT-006"),
        _threshold("reader_pull_score >= 0.70", reader_metrics["reader_pull_score"] >= 0.70, f"reader_pull_score={reader_metrics['reader_pull_score']}", "NG-ROLLOUT-002"),
        _threshold("narrative_ux_cross_surface_status == PASS", narrative["cross_surface_id_status"] == "PASS", f"cross_surface_id_status={narrative['cross_surface_id_status']}", "NG-ROLLOUT-005"),
        _threshold("v5_no_overwrite_check == PASS", summary["v5_no_overwrite_check"]["passed"] is True, f"v5_no_overwrite_check={summary['v5_no_overwrite_check']['passed']}", "NG-DURABLE-001"),
        _threshold("pilot_no_overwrite_check == PASS", summary["pilot_no_overwrite_check"]["passed"] is True, f"pilot_no_overwrite_check={summary['pilot_no_overwrite_check']['passed']}", "NG-ROLLOUT-004"),
        _threshold("durable_output_status == PASS", summary["durable_output_status"] == "PASS", f"durable_output_status={summary['durable_output_status']}", "NG-DURABLE-001"),
    ]

    for chapter_id, metrics in per_chapter_metrics.items():
        threshold_results.extend(
            [
                _threshold(f"{chapter_id} dialogue_exchange_count >= 1", metrics["dialogue_exchange_count"] >= 1, f"dialogue_exchange_count={metrics['dialogue_exchange_count']}", "NG-ROLLOUT-002"),
                _threshold(f"{chapter_id} action_turn_count >= 1", metrics["action_turn_count"] >= 1, f"action_turn_count={metrics['action_turn_count']}", "NG-ROLLOUT-002"),
                _threshold(f"{chapter_id} explicit_cost_or_info_drop_count >= 1", metrics["explicit_cost_or_info_drop_count"] >= 1, f"explicit_cost_or_info_drop_count={metrics['explicit_cost_or_info_drop_count']}", "NG-ROLLOUT-002"),
            ]
        )

    rollout_reason_codes = sorted({item["reason_code"] for item in threshold_results if item["status"] == "FAIL" and item.get("reason_code")})
    release_reason_codes = ["RH-STAB-001"]
    review_status = "PASS" if not rollout_reason_codes else "FAIL"
    review = {
        "schema": "corrective_rollout_review_v1",
        "generated_at_utc": now_utc(),
        "status": review_status,
        "reason_codes": rollout_reason_codes,
        "rollout_reason_codes": rollout_reason_codes,
        "release_reason_codes": release_reason_codes,
        "threshold_results": threshold_results,
        "route_beat_realization": route_metrics,
        "voice_metrics": voice_metrics,
        "reader_metrics": reader_metrics,
        "per_chapter_metrics": per_chapter_metrics,
        "narrative_ux_packet": str(ROLLOUT_NARRATIVE_OUTPUTS["json"]),
        "truth_report": str(ROLLOUT_OUTPUTS["truth_report_json"]),
    }
    board = {
        "schema": "fullchain_validation_board_corrective_rollout_v1",
        "generated_at_utc": now_utc(),
        "overall_status": "PASS" if review_status == "PASS" else "NO_GO",
        "pilot_rollout_authorized": review_status == "PASS",
        "reason_codes": rollout_reason_codes,
        "rollout_status": "PASS" if review_status == "PASS" else "NO_GO",
        "cutover_status": "HOLD",
        "rollout_reason_codes": rollout_reason_codes,
        "cutover_reason_codes": release_reason_codes,
        "checks": [
            {"check_id": "content_truth", "status": "PASS" if summary["meta_leak_count"] == 0 else "FAIL"},
            {"check_id": "route_beat_chain", "status": "PASS" if route_metrics["route_beat_realization_score"] == 1.0 else "FAIL"},
            {"check_id": "voice_and_decision_order", "status": "PASS" if voice_metrics["voice_separation_score"] >= 0.70 else "FAIL"},
            {"check_id": "narrative_ux_cross_surface", "status": "PASS" if narrative["cross_surface_id_status"] == "PASS" else "FAIL"},
            {"check_id": "pilot_lock", "status": "PASS" if summary["pilot_no_overwrite_check"]["passed"] else "FAIL"},
            {"check_id": "durable_retention", "status": "PASS" if summary["durable_output_status"] == "PASS" else "FAIL"},
            {"check_id": "stability_window", "status": "HOLD"},
        ],
    }

    write_json(ROLLOUT_QA_OUTPUTS["json"], review)
    write_markdown(ROLLOUT_QA_OUTPUTS["md"], render_qa_report(review))
    write_json(BOARD_JSON_PATH, board)
    write_markdown(BOARD_MD_PATH, render_board(board))

    if review_status != "PASS":
        print(f"RESULT=FAIL ns_corrective_rollout_qa_v1 rollout_reason_codes={','.join(rollout_reason_codes) or 'none'}")
        return 1
    print(f"RESULT=PASS ns_corrective_rollout_qa_v1 review={ROLLOUT_QA_OUTPUTS['json']} board={BOARD_JSON_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
