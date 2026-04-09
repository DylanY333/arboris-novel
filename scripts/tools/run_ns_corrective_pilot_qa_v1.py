#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path

from combined_corrective_story_v1_common import (
    BOARD_JSON_PATH,
    BOARD_MD_PATH,
    INPUT_PATHS,
    NARRATIVE_OUTPUTS,
    PILOT_OUTPUTS,
    QA_OUTPUTS,
    ROUTE_BEAT_CHECKS,
    build_after_leak_report,
    count_dialogue_metrics,
    load_json,
    load_voice_registry,
    now_utc,
    parse_story_chapters,
    reader_pull_score,
    render_board,
    render_qa_report,
    route_beat_realization_score,
    similarity,
    voice_separation_score,
    write_json,
    write_markdown,
)


def _threshold(threshold_id: str, passed: bool, detail: str, reason_code: str | None = None) -> dict:
    payload = {
        "threshold_id": threshold_id,
        "status": "PASS" if passed else "FAIL",
        "detail": detail,
    }
    if reason_code and not passed:
        payload["reason_code"] = reason_code
    return payload


def main() -> int:
    strategy = load_json(PILOT_OUTPUTS["strategy_json"])
    summary = load_json(PILOT_OUTPUTS["summary_json"])
    narrative_packet = load_json(NARRATIVE_OUTPUTS["json"])
    voice_registry = load_voice_registry()

    rewrites = {
        "ch-01": PILOT_OUTPUTS["chapter1_md"].read_text(),
        "ch-02": PILOT_OUTPUTS["chapter2_md"].read_text(),
        "ch-03": PILOT_OUTPUTS["chapter3_md"].read_text(),
    }
    after_leaks = build_after_leak_report(rewrites)
    parsed = {chapter_id: parse_story_chapters(text)[0] for chapter_id, text in rewrites.items()}
    opening_similarity_max = max(
        similarity(parsed["ch-01"]["paragraphs"][0], parsed["ch-02"]["paragraphs"][0]),
        similarity(parsed["ch-01"]["paragraphs"][0], parsed["ch-03"]["paragraphs"][0]),
        similarity(parsed["ch-02"]["paragraphs"][0], parsed["ch-03"]["paragraphs"][0]),
    )
    mid_body_similarity_max = max(
        similarity(parsed["ch-01"]["paragraphs"][2], parsed["ch-02"]["paragraphs"][2]),
        similarity(parsed["ch-01"]["paragraphs"][2], parsed["ch-03"]["paragraphs"][2]),
        similarity(parsed["ch-02"]["paragraphs"][2], parsed["ch-03"]["paragraphs"][2]),
    )
    ending_similarity_max = max(
        similarity(parsed["ch-01"]["paragraphs"][-1], parsed["ch-02"]["paragraphs"][-1]),
        similarity(parsed["ch-01"]["paragraphs"][-1], parsed["ch-03"]["paragraphs"][-1]),
        similarity(parsed["ch-02"]["paragraphs"][-1], parsed["ch-03"]["paragraphs"][-1]),
    )
    route_metrics = route_beat_realization_score(strategy, rewrites)
    voice_metrics = voice_separation_score(voice_registry, rewrites)
    reader_metrics = reader_pull_score(rewrites)

    per_chapter_metrics = {}
    for chapter_id, text in rewrites.items():
        per_chapter_metrics[chapter_id] = count_dialogue_metrics(text)

    threshold_results = [
        _threshold("meta_leak_count == 0", after_leaks["leak_count"] == 0, f"meta_leak_count={after_leaks['leak_count']}", "NG-CORR-001"),
        _threshold(
            "opening_skeleton_similarity_max < 0.55",
            opening_similarity_max < 0.55,
            f"opening_skeleton_similarity_max={opening_similarity_max:.4f}",
            "NG-CORR-002",
        ),
        _threshold(
            "mid_body_skeleton_similarity_max < 0.55",
            mid_body_similarity_max < 0.55,
            f"mid_body_skeleton_similarity_max={mid_body_similarity_max:.4f}",
            "NG-CORR-002",
        ),
        _threshold(
            "ending_pattern_similarity_max < 0.45",
            ending_similarity_max < 0.45,
            f"ending_pattern_similarity_max={ending_similarity_max:.4f}",
            "NG-CORR-002",
        ),
        _threshold(
            "route_beat_realization_score == 1.0",
            route_metrics["route_beat_realization_score"] == 1.0,
            f"route_beat_realization_score={route_metrics['route_beat_realization_score']}",
            "NG-CORR-003",
        ),
        _threshold(
            "voice_separation_score >= 0.70",
            voice_metrics["voice_separation_score"] >= 0.70,
            f"voice_separation_score={voice_metrics['voice_separation_score']}",
            "NG-CORR-002",
        ),
        _threshold(
            "reader_pull_score >= 0.70",
            reader_metrics["reader_pull_score"] >= 0.70,
            f"reader_pull_score={reader_metrics['reader_pull_score']}",
            "NG-CORR-002",
        ),
        _threshold(
            "narrative_ux_cross_surface_status == PASS",
            narrative_packet["cross_surface_id_status"] == "PASS",
            f"cross_surface_id_status={narrative_packet['cross_surface_id_status']}",
            "NG-CORR-005",
        ),
        _threshold(
            "durable_retention_status == PASS",
            summary["durable_output_status"] == "PASS" and summary["no_overwrite_check"]["passed"] is True,
            f"durable_output_status={summary['durable_output_status']} no_overwrite={summary['no_overwrite_check']['passed']}",
            "NG-DURABLE-001",
        ),
    ]

    for chapter_id, metrics in per_chapter_metrics.items():
        threshold_results.extend(
            [
                _threshold(
                    f"{chapter_id} dialogue_exchange_count >= 1",
                    metrics["dialogue_exchange_count"] >= 1,
                    f"dialogue_exchange_count={metrics['dialogue_exchange_count']}",
                    "NG-CORR-002",
                ),
                _threshold(
                    f"{chapter_id} dialogue_turn_count >= 4",
                    metrics["dialogue_turn_count"] >= 4,
                    f"dialogue_turn_count={metrics['dialogue_turn_count']}",
                    "NG-CORR-002",
                ),
                _threshold(
                    f"{chapter_id} action_turn_count >= 1",
                    metrics["action_turn_count"] >= 1,
                    f"action_turn_count={metrics['action_turn_count']}",
                    "NG-CORR-002",
                ),
                _threshold(
                    f"{chapter_id} explicit_cost_or_info_drop_count >= 1",
                    metrics["explicit_cost_or_info_drop_count"] >= 1,
                    f"explicit_cost_or_info_drop_count={metrics['explicit_cost_or_info_drop_count']}",
                    "NG-CORR-002",
                ),
            ]
        )

    reason_codes = sorted(
        {
            item["reason_code"]
            for item in threshold_results
            if item["status"] == "FAIL" and item.get("reason_code")
        }
    )
    status = "PASS" if not reason_codes else "FAIL"
    report = {
        "schema": "corrective_pilot_review_v1",
        "generated_at_utc": now_utc(),
        "status": status,
        "reason_codes": reason_codes,
        "threshold_results": threshold_results,
        "route_beat_realization": route_metrics,
        "voice_metrics": voice_metrics,
        "reader_metrics": reader_metrics,
        "per_chapter_metrics": per_chapter_metrics,
        "narrative_ux_packet": str(NARRATIVE_OUTPUTS["json"]),
        "pilot_summary": str(PILOT_OUTPUTS["summary_json"]),
    }
    board = {
        "schema": "fullchain_validation_board_corrective_pilot_v1",
        "generated_at_utc": now_utc(),
        "scope": "pilot_only",
        "overall_status": "PASS" if status == "PASS" else "NO_GO",
        "pilot_rollout_authorized": status == "PASS",
        "reason_codes": reason_codes,
        "checks": [
            {
                "check_id": "content_truth",
                "status": "PASS" if after_leaks["leak_count"] == 0 else "FAIL",
            },
            {
                "check_id": "structure_truth",
                "status": "PASS" if opening_similarity_max < 0.55 and mid_body_similarity_max < 0.55 and ending_similarity_max < 0.45 else "FAIL",
            },
            {
                "check_id": "route_beat_realization",
                "status": "PASS" if route_metrics["route_beat_realization_score"] == 1.0 else "FAIL",
            },
            {
                "check_id": "voice_and_decision_order",
                "status": "PASS" if voice_metrics["voice_separation_score"] >= 0.70 else "FAIL",
            },
            {
                "check_id": "narrative_ux_cross_surface",
                "status": "PASS" if narrative_packet["cross_surface_id_status"] == "PASS" else "FAIL",
            },
            {
                "check_id": "durable_retention",
                "status": "PASS" if summary["durable_output_status"] == "PASS" and summary["no_overwrite_check"]["passed"] else "FAIL",
            },
        ],
    }

    write_json(QA_OUTPUTS["json"], report)
    write_markdown(QA_OUTPUTS["md"], render_qa_report(report))
    write_json(BOARD_JSON_PATH, board)
    write_markdown(BOARD_MD_PATH, render_board(board))

    if status != "PASS":
        print(f"RESULT=FAIL ns_corrective_pilot_qa_v1 reason_codes={','.join(reason_codes) or 'none'}")
        return 1
    print(f"RESULT=PASS ns_corrective_pilot_qa_v1 review={QA_OUTPUTS['json']} board={BOARD_JSON_PATH}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
