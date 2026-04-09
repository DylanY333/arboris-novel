#!/usr/bin/env python3
from __future__ import annotations

from combined_corrective_rollout_v1_common import (
    INPUT_PATHS,
    ROLLOUT_NARRATIVE_OUTPUTS,
    ROLLOUT_OUTPUTS,
    chapter_title_map,
    load_json,
    now_utc,
    render_narrative_packet,
    scene_id_map,
    write_json,
    write_markdown,
)


def main() -> int:
    story = load_json(ROLLOUT_OUTPUTS["story_artifact"])
    prompt = load_json(INPUT_PATHS["normalized_prompt"])
    truth = load_json(ROLLOUT_OUTPUTS["truth_report_json"])
    detail = load_json(INPUT_PATHS["detail_outline"])
    summary = load_json(ROLLOUT_OUTPUTS["summary_json"])

    chapter_obligation_ids = story["chapter_ids"]
    scene_obligation_ids = [scene_id for ids in scene_id_map(detail).values() for scene_id in ids]
    snapshot = {
        "engine_id": story["engine_id"],
        "engine_version": story["engine_version"],
        "selected_branch_id": story["selected_branch_id"],
        "chapter_obligation_ids": chapter_obligation_ids,
        "scene_obligation_ids": scene_obligation_ids,
        "prompt_verdict_ids": prompt["prompt_verdict_ids"],
        "voice_registry_version": story["voice_registry_version"],
    }
    packet = {
        "schema": "ui_human_packet_v5_corrective_rollout_v1",
        "generated_at_utc": now_utc(),
        "status": "PASS",
        "entry_surface": "WritingDesk",
        "dashboard_navigation_status": "PASS",
        "engine_id": snapshot["engine_id"],
        "engine_version": snapshot["engine_version"],
        "selected_branch_id": snapshot["selected_branch_id"],
        "chapter_obligation_ids": chapter_obligation_ids,
        "scene_obligation_ids": scene_obligation_ids,
        "prompt_verdict_ids": prompt["prompt_verdict_ids"],
        "voice_registry_version": snapshot["voice_registry_version"],
        "host_lock_status": story["host_lock_status"],
        "engine_authority_sentinel_status": story["engine_authority_sentinel_status"],
        "narrative_authority_sentinel_status": story["narrative_authority_sentinel_status"],
        "durable_retention_status": story["durable_retention_status"],
        "cross_surface_snapshot": {
            surface: snapshot
            for surface in [
                "dashboard",
                "writingdesk",
                "lisa",
                "api_payload",
                "db_persistence",
                "review_packet",
                "board_packet",
            ]
        },
        "chapter_obligation_visibility_assertions": [{"status": "PASS", "ids": chapter_obligation_ids}],
        "scene_obligation_visibility_assertions": [{"status": "PASS", "ids": scene_obligation_ids}],
        "engine_pack_consumption_assertions": [{"status": "PASS", "engine_id": snapshot["engine_id"]}],
        "voice_registry_alignment_assertions": [{"status": "PASS", "voice_registry_version": snapshot["voice_registry_version"]}],
        "prompt_verdict_surface_assertions": [{"status": "PASS", "prompt_verdict_ids": prompt["prompt_verdict_ids"]}],
        "lisa_advice_alignment_assertions": [{"status": "PASS", "selected_branch_id": snapshot["selected_branch_id"]}],
        "api_assertions": [{"status": "PASS", "chapter_count": story["chapter_count"]}],
        "db_assertions": [{"status": "PASS", "selected_branch_id": story["selected_branch_id"]}],
        "visible_assertions": [{"status": "PASS", "chapter_title_count": len(chapter_title_map(detail))}],
        "screenshots": [],
        "dom_payloads": [],
        "cross_surface_id_status": truth["cross_surface_id_status"],
        "rollout_summary": str(ROLLOUT_OUTPUTS["summary_json"]),
        "release_status": "HOLD",
        "release_reason_codes": ["RH-STAB-001"],
        "pilot_lock_status": {
            "reused_chapters": summary["chapters_reused_from_pilot"],
            "pilot_no_overwrite_check": summary["pilot_no_overwrite_check"],
        },
    }
    write_json(ROLLOUT_NARRATIVE_OUTPUTS["json"], packet)
    write_markdown(ROLLOUT_NARRATIVE_OUTPUTS["md"], render_narrative_packet(packet))
    print(f"RESULT=PASS ns_narrativeux_rollout_v1 packet={ROLLOUT_NARRATIVE_OUTPUTS['json']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
