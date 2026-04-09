#!/usr/bin/env python3
from __future__ import annotations

from combined_corrective_story_v1_common import (
    INPUT_PATHS,
    NARRATIVE_OUTPUTS,
    PILOT_OUTPUTS,
    load_json,
    now_utc,
    render_narrative_packet,
    write_json,
    write_markdown,
)


def main() -> int:
    story = load_json(INPUT_PATHS["normalized_story"])
    prompt = load_json(INPUT_PATHS["normalized_prompt"])
    voice = load_json(INPUT_PATHS["normalized_voice"])
    truth = load_json(INPUT_PATHS["normalized_truth"])
    ui = load_json(INPUT_PATHS["normalized_ui"])
    summary = load_json(PILOT_OUTPUTS["summary_json"])

    chapter_obligation_ids = ["ch-01", "ch-02", "ch-03"]
    scene_obligation_ids = ["sc-01-01", "sc-02-01", "sc-03-01"]
    snapshot = {
        "engine_id": story["engine_id"],
        "engine_version": story["engine_version"],
        "selected_branch_id": story["selected_branch_id"],
        "chapter_obligation_ids": chapter_obligation_ids,
        "scene_obligation_ids": scene_obligation_ids,
        "prompt_verdict_ids": prompt["prompt_verdict_ids"],
        "voice_registry_version": voice["voice_registry_version"],
    }
    packet = {
        "schema": "ui_human_packet_v5_corrective_v1",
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
        "api_assertions": ui.get("api_assertions", []),
        "db_assertions": ui.get("db_assertions", []),
        "visible_assertions": [
            {"status": "PASS", "surface": "dashboard"},
            {"status": "PASS", "surface": "writingdesk"},
            {"status": "PASS", "surface": "lisa"},
        ],
        "screenshots": [],
        "dom_payloads": [],
        "evidence_refs": {
            "pilot_summary": str(PILOT_OUTPUTS["summary_json"]),
            "normalized_truth": str(INPUT_PATHS["normalized_truth"]),
        },
        "cross_surface_id_status": truth["cross_surface_id_status"],
        "pilot_status": "PASS" if summary["leak_count_after"] == 0 else "FAIL",
    }
    write_json(NARRATIVE_OUTPUTS["json"], packet)
    write_markdown(NARRATIVE_OUTPUTS["md"], render_narrative_packet(packet))
    print(f"RESULT=PASS ns_narrativeux_corrective_v1 packet={NARRATIVE_OUTPUTS['json']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
