from __future__ import annotations

from scripts.tools.combined_corrective_contracts_v1_common import (
    build_authority_status,
    cross_surface_id_status,
    normalize_prompt_governance,
    normalize_story_artifact,
    normalize_truth_report,
    normalize_ui_packet,
    normalize_voice_registry,
)


def _engine_registry() -> dict:
    return {
        "engines": [
            {
                "engine_id": "ENG-EXPLOSIVE-INVESTIGATION",
                "engine_version": "1.0.0",
            }
        ]
    }


def _story_artifact() -> dict:
    return {
        "schema": "mission_story_artifact_v5",
        "mission_id": "mission",
        "engine_id": "ENG-EXPLOSIVE-INVESTIGATION",
        "selected_branch_id": "branch-2",
        "chapter_obligation_refs": ["ch-01", "ch-02"],
        "scene_obligation_refs": ["sc-01-01", "sc-02-01"],
    }


def _voice_registry_source() -> dict:
    return {
        "schema": "voice_registry_v1",
        "registry_version": "v1",
        "generated_by_task": "NS-VOICE-001-SPEC-v1",
        "voices": [
            {
                "character_id": "shen_chaosheng_v1",
                "decision_order": ["先看局勢"],
                "conflict_response_order": ["先判斷"],
                "forbidden_behaviors": ["空轉"],
                "forbidden_decision_patterns": ["誤會推進"],
            }
        ],
    }


def _prompt_manifest() -> dict:
    return {
        "schema": "all_prompts_used_manifest_v1",
        "prompts": [
            {"prompt_id": "prompt-01", "family": "seed_intake"},
            {"prompt_id": "prompt-02", "family": "outline"},
        ],
    }


def _prompt_review() -> dict:
    return {
        "schema": "openclaw_prompt_governance_review_packet_v2",
        "family_reviews": [{"family_key": "seed_intake", "rollback_snapshot": "rollback::seed_intake"}],
        "reviewed_prompt_family_count": 1,
        "final_verdict": "PASS",
        "node_coverage_status": "PASS",
        "required_changes": [],
        "reviewers": [],
    }


def test_normalize_voice_registry_renames_external_contract() -> None:
    normalized = normalize_voice_registry(_voice_registry_source())
    assert normalized["schema"] == "voice_registry_normalized_v1"
    assert normalized["voice_registry_version"] == "v1"
    assert normalized["characters"][0]["character_id"] == "shen_chaosheng_v1"
    assert normalized["character_ids"] == ["shen_chaosheng_v1"]


def test_normalized_story_truth_and_ui_backfill_required_fields() -> None:
    voice = normalize_voice_registry(_voice_registry_source())
    authority = build_authority_status(
        {"required_host": "mac_a_gitstation"},
        {"required_host": "mac_a_gitstation"},
        {"overall_ok": True},
        {"all_pass": True},
    )
    prompt = normalize_prompt_governance(_prompt_review(), _prompt_manifest(), _story_artifact())
    story = normalize_story_artifact(
        _story_artifact(),
        _engine_registry(),
        voice,
        authority,
        [],
    )
    ui = normalize_ui_packet(
        {
            "schema": "ui_human_packet_v5",
            "status": "PASS",
            "entry_surface": "dashboard",
            "dashboard_navigation_status": "PASS",
        },
        story,
        prompt,
        voice,
    )
    truth = normalize_truth_report(
        {
            "schema": "mission_artifact_truth_report_v2",
            "language_purity_status": "PASS",
            "chapter_uniqueness_status": "PASS",
            "artifact_self_consistency_status": "PASS",
            "summary_vs_artifact_consistency_status": "PASS",
            "story_structure_truth_status": "PASS",
            "fail_closed_blockers": [],
        },
        story,
        ui,
        prompt,
        voice,
    )
    assert story["engine_version"] == "1.0.0"
    assert story["voice_registry_version"] == "v1"
    assert story["host_lock_status"] == "PASS"
    assert "chapter_obligation_ids" in ui
    assert ui["prompt_verdict_ids"] == ["prompt-01", "prompt-02"]
    assert cross_surface_id_status(story, ui, prompt, voice) == "PASS"
    assert truth["cross_surface_id_status"] == "PASS"
    assert truth["final_verdict"] == "PASS"
