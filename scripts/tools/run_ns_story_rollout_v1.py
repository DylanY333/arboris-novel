#!/usr/bin/env python3
from __future__ import annotations

from pathlib import Path

from combined_corrective_rollout_v1_common import (
    INPUT_PATHS,
    LOCKED_V5_PATHS,
    PILOT_ROOT,
    ROLLOUT_OUTPUTS,
    ROLLOUT_ROOT,
    ROOT,
    build_retention_receipt,
    build_rollout_meta_leak_report,
    build_rollout_repetition_report,
    build_rollout_story_bundle,
    compute_hashes,
    compose_full_story,
    load_json,
    load_voice_registry,
    now_utc,
    pilot_locked_paths,
    pilot_rewrites,
    route_beat_chain,
    rollout_publishability_review,
    rollout_story_artifact,
    rollout_summary,
    rollout_truth_report,
    write_json,
    write_markdown,
)


def _preflight() -> None:
    required = [
        *INPUT_PATHS.values(),
        ROOT / ".novel_system_authority/ENGINE_AUTHORITY_SENTINEL.json",
        ROOT / ".novel_system_authority/NARRATIVE_AUTHORITY_SENTINEL.json",
        PILOT_ROOT / "corrective_execution_summary_v1.json",
        PILOT_ROOT / "chapter_1_rewrite_scene_based_v1.md",
        PILOT_ROOT / "chapter_2_rewrite_scene_based_v1.md",
        PILOT_ROOT / "chapter_3_rewrite_scene_based_v1.md",
    ]
    missing = [str(path) for path in required if not path.exists()]
    if missing:
        raise SystemExit(f"missing_required_inputs:{missing}")
    pilot_review = load_json(PILOT_ROOT / "qa/corrective_pilot_review_v1.json")
    if pilot_review.get("status") != "PASS":
        raise SystemExit("pilot_review_not_pass")


def main() -> int:
    _preflight()

    v5_hashes_before = compute_hashes(LOCKED_V5_PATHS)
    pilot_paths = pilot_locked_paths()
    pilot_hashes_before = compute_hashes(pilot_paths)

    detail_outline = load_json(INPUT_PATHS["detail_outline"])
    voice_registry = load_voice_registry()
    chapter_bundle = build_rollout_story_bundle(detail_outline, voice_registry)
    full_story_text = compose_full_story(chapter_bundle)

    leak_report = build_rollout_meta_leak_report({k: v for k, v in chapter_bundle.items() if k not in {"ch-01", "ch-02", "ch-03"}})
    repetition_report = build_rollout_repetition_report(chapter_bundle)
    route_metrics = route_beat_chain(full_story_text)
    story_artifact = rollout_story_artifact(detail_outline, full_story_text)
    publishability = rollout_publishability_review(story_artifact, leak_report, route_metrics)
    truth_report = rollout_truth_report(story_artifact, leak_report, repetition_report, route_metrics)

    write_markdown(ROLLOUT_OUTPUTS["story_md"], full_story_text)
    write_json(ROLLOUT_OUTPUTS["story_artifact"], story_artifact)
    write_json(ROLLOUT_OUTPUTS["publishability_review_json"], publishability)
    write_markdown(ROLLOUT_OUTPUTS["publishability_review_md"], "\n".join([
        "# Mission Publishability Review v5 Corrective Rollout v1",
        "",
        f"- generated_at_utc: `{publishability['generated_at_utc']}`",
        f"- status: `{publishability['status']}`",
        f"- engine_id: `{publishability['engine_id']}`",
        f"- selected_branch_id: `{publishability['selected_branch_id']}`",
        "",
        "## Review Notes",
        *[f"- {note}" for note in publishability["review_notes"]],
    ]))
    write_json(ROLLOUT_OUTPUTS["truth_report_json"], truth_report)
    write_json(ROLLOUT_OUTPUTS["meta_leak_json"], leak_report)
    write_json(ROLLOUT_OUTPUTS["chapter_repetition_json"], repetition_report)

    v5_hashes_after = compute_hashes(LOCKED_V5_PATHS)
    pilot_hashes_after = compute_hashes(pilot_paths)
    output_paths = [
        ROLLOUT_OUTPUTS["story_md"],
        ROLLOUT_OUTPUTS["story_artifact"],
        ROLLOUT_OUTPUTS["publishability_review_json"],
        ROLLOUT_OUTPUTS["publishability_review_md"],
        ROLLOUT_OUTPUTS["truth_report_json"],
        ROLLOUT_OUTPUTS["meta_leak_json"],
        ROLLOUT_OUTPUTS["chapter_repetition_json"],
    ]
    retention = build_retention_receipt(
        v5_hashes_before,
        v5_hashes_after,
        output_paths,
        [Path("/Users/dylanyeh/plane_import/audit/v3"), ROOT / "artifacts"],
    )
    retention["pilot_input_hashes_before"] = pilot_hashes_before
    retention["pilot_input_hashes_after"] = pilot_hashes_after
    retention["pilot_no_overwrite_check"] = {
        "passed": pilot_hashes_before == pilot_hashes_after,
        "before": pilot_hashes_before,
        "after": pilot_hashes_after,
    }
    write_json(ROLLOUT_OUTPUTS["retention_json"], retention)

    summary = rollout_summary(detail_outline, story_artifact, leak_report, repetition_report, route_metrics, retention)
    write_json(ROLLOUT_OUTPUTS["summary_json"], summary)

    if leak_report["leak_count"] != 0:
        print("RESULT=FAIL ns_story_rollout_v1 rollout_leaks_remaining")
        return 1
    if retention["durable_output_status"] != "PASS":
        print("RESULT=FAIL ns_story_rollout_v1 durable_retention")
        return 1
    if retention["no_overwrite_check"]["passed"] is not True:
        print("RESULT=FAIL ns_story_rollout_v1 v5_overwrite_detected")
        return 1
    if retention["pilot_no_overwrite_check"]["passed"] is not True:
        print("RESULT=FAIL ns_story_rollout_v1 pilot_overwrite_detected")
        return 1
    if route_metrics["route_beat_realization_score"] != 1.0:
        print("RESULT=FAIL ns_story_rollout_v1 route_chain_incomplete")
        return 1

    print(
        "RESULT=PASS ns_story_rollout_v1 "
        f"story_json={ROLLOUT_OUTPUTS['story_artifact']} "
        f"summary_json={ROLLOUT_OUTPUTS['summary_json']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
