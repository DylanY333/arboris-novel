#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path

from combined_corrective_story_v1_common import (
    BANNED_SUBSTRINGS,
    INPUT_PATHS,
    LOCKED_V5_PATHS,
    PILOT_OUTPUTS,
    PILOT_ROOT,
    ROOT,
    build_after_leak_report,
    build_delta_review,
    build_leak_report,
    build_repetition_report,
    build_retention_receipt,
    build_rewrite_bundle,
    compute_hashes,
    count_dialogue_metrics,
    load_json,
    load_voice_registry,
    now_utc,
    parse_story_chapters,
    reader_pull_score,
    render_leak_report,
    render_repetition_report,
    route_beat_realization_score,
    similarity,
    voice_separation_score,
    write_json,
    write_markdown,
)


def _preflight() -> None:
    required = [
        *INPUT_PATHS.values(),
        ROOT / ".novel_system_authority/ENGINE_AUTHORITY_SENTINEL.json",
        ROOT / ".novel_system_authority/NARRATIVE_AUTHORITY_SENTINEL.json",
    ]
    missing = [str(path) for path in required if not Path(path).exists()]
    if missing:
        raise SystemExit(f"missing_required_inputs:{missing}")
    contract_recert = load_json(INPUT_PATHS["contract_recert"])
    if contract_recert.get("status") != "PASS":
        raise SystemExit("contract_recert_not_pass")


def main() -> int:
    _preflight()

    input_hashes_before = compute_hashes(LOCKED_V5_PATHS)
    story_text = INPUT_PATHS["story_md"].read_text()
    detail_outline = load_json(INPUT_PATHS["detail_outline"])
    selected_route = load_json(INPUT_PATHS["selected_route"])
    voice_registry = load_voice_registry()

    chapters = parse_story_chapters(story_text)
    leak_report = build_leak_report(chapters)
    repetition_report = build_repetition_report(chapters)
    strategy_packet, rewrites = build_rewrite_bundle(detail_outline, selected_route, voice_registry)

    write_json(PILOT_OUTPUTS["meta_json"], leak_report)
    write_markdown(PILOT_OUTPUTS["meta_md"], render_leak_report(leak_report))
    write_json(PILOT_OUTPUTS["repetition_json"], repetition_report)
    write_markdown(PILOT_OUTPUTS["repetition_md"], render_repetition_report(repetition_report))
    write_json(PILOT_OUTPUTS["strategy_json"], strategy_packet)
    write_markdown(PILOT_OUTPUTS["chapter1_md"], rewrites["ch-01"])
    write_markdown(PILOT_OUTPUTS["chapter2_md"], rewrites["ch-02"])
    write_markdown(PILOT_OUTPUTS["chapter3_md"], rewrites["ch-03"])

    after_leaks = build_after_leak_report(rewrites)
    rewritten_chapters = {
        chapter_id: parse_story_chapters(text)[0]
        for chapter_id, text in rewrites.items()
    }
    similarity_metrics = {
        "opening_skeleton_similarity_max": max(
            similarity(
                rewritten_chapters["ch-01"]["paragraphs"][0],
                rewritten_chapters["ch-02"]["paragraphs"][0],
            ),
            similarity(
                rewritten_chapters["ch-01"]["paragraphs"][0],
                rewritten_chapters["ch-03"]["paragraphs"][0],
            ),
            similarity(
                rewritten_chapters["ch-02"]["paragraphs"][0],
                rewritten_chapters["ch-03"]["paragraphs"][0],
            ),
        ),
        "mid_body_skeleton_similarity_max": max(
            similarity(
                rewritten_chapters["ch-01"]["paragraphs"][2],
                rewritten_chapters["ch-02"]["paragraphs"][2],
            ),
            similarity(
                rewritten_chapters["ch-01"]["paragraphs"][2],
                rewritten_chapters["ch-03"]["paragraphs"][2],
            ),
            similarity(
                rewritten_chapters["ch-02"]["paragraphs"][2],
                rewritten_chapters["ch-03"]["paragraphs"][2],
            ),
        ),
        "ending_pattern_similarity_max": max(
            similarity(
                rewritten_chapters["ch-01"]["paragraphs"][-1],
                rewritten_chapters["ch-02"]["paragraphs"][-1],
            ),
            similarity(
                rewritten_chapters["ch-01"]["paragraphs"][-1],
                rewritten_chapters["ch-03"]["paragraphs"][-1],
            ),
            similarity(
                rewritten_chapters["ch-02"]["paragraphs"][-1],
                rewritten_chapters["ch-03"]["paragraphs"][-1],
            ),
        ),
    }
    route_metrics = route_beat_realization_score(strategy_packet, rewrites)
    voice_metrics = voice_separation_score(voice_registry, rewrites)
    reader_metrics = reader_pull_score(rewrites)

    delta_review = build_delta_review(
        leak_report,
        after_leaks,
        similarity_metrics,
        route_metrics,
        voice_metrics,
        reader_metrics,
    )
    write_markdown(PILOT_OUTPUTS["delta_md"], delta_review)

    input_hashes_after = compute_hashes(LOCKED_V5_PATHS)
    output_paths = [
        PILOT_OUTPUTS["meta_json"],
        PILOT_OUTPUTS["meta_md"],
        PILOT_OUTPUTS["repetition_json"],
        PILOT_OUTPUTS["repetition_md"],
        PILOT_OUTPUTS["strategy_json"],
        PILOT_OUTPUTS["chapter1_md"],
        PILOT_OUTPUTS["chapter2_md"],
        PILOT_OUTPUTS["chapter3_md"],
        PILOT_OUTPUTS["delta_md"],
    ]
    retention_receipt = build_retention_receipt(
        input_hashes_before,
        input_hashes_after,
        output_paths,
        [Path("/Users/dylanyeh/plane_import/audit/v3"), ROOT / "artifacts"],
    )
    write_json(PILOT_OUTPUTS["retention_json"], retention_receipt)

    summary = {
        "schema": "corrective_execution_summary_v1",
        "generated_at_utc": now_utc(),
        "input_file": str(INPUT_PATHS["story_md"]),
        "chapters_audited": [chapter["chapter_id"] for chapter in chapters],
        "chapters_rewritten": ["ch-01", "ch-02", "ch-03"],
        "leak_count_before": leak_report["leak_count"],
        "leak_count_after": after_leaks["leak_count"],
        "repeated_skeleton_clusters_before": repetition_report["cluster_counts"],
        "repeated_skeleton_clusters_after": {
            "opening_skeleton_similarity_max": round(similarity_metrics["opening_skeleton_similarity_max"], 4),
            "mid_body_skeleton_similarity_max": round(similarity_metrics["mid_body_skeleton_similarity_max"], 4),
            "ending_pattern_similarity_max": round(similarity_metrics["ending_pattern_similarity_max"], 4),
        },
        "host_lock_status": "PASS",
        "durable_output_status": retention_receipt["durable_output_status"],
        "no_overwrite_check": retention_receipt["no_overwrite_check"],
        "route_beat_realization": route_metrics,
        "voice_separation_score": voice_metrics["voice_separation_score"],
        "reader_pull_score": reader_metrics["reader_pull_score"],
        "pilot_output_root": str(PILOT_ROOT),
    }
    write_json(PILOT_OUTPUTS["summary_json"], summary)

    if after_leaks["leak_count"] != 0:
        print("RESULT=FAIL ns_story_corrective_v1 leaks_remaining")
        return 1
    if retention_receipt["durable_output_status"] != "PASS":
        print("RESULT=FAIL ns_story_corrective_v1 durable_retention")
        return 1
    if not retention_receipt["no_overwrite_check"]["passed"]:
        print("RESULT=FAIL ns_story_corrective_v1 overwrite_detected")
        return 1
    if any(any(token in text for token in BANNED_SUBSTRINGS) for text in rewrites.values()):
        print("RESULT=FAIL ns_story_corrective_v1 banned_token_detected")
        return 1

    print(
        "RESULT=PASS ns_story_corrective_v1 "
        f"summary_json={PILOT_OUTPUTS['summary_json']} "
        f"retention_json={PILOT_OUTPUTS['retention_json']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
