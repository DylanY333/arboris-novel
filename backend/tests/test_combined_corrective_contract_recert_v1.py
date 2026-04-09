from __future__ import annotations

from scripts.tools.run_ns_contract_recert_v1 import build_recert_report


def _voice() -> dict:
    return {
        "voice_registry_version": "v1",
        "characters": [{"character_id": "shen_chaosheng_v1"}],
    }


def _story() -> dict:
    return {
        "engine_id": "ENG-EXPLOSIVE-INVESTIGATION",
        "engine_version": "1.0.0",
        "selected_branch_id": "branch-2",
        "chapter_obligation_refs": ["ch-01", "ch-02"],
        "scene_obligation_refs": ["sc-01-01", "sc-02-01"],
        "voice_registry_version": "v1",
        "host_lock_status": "PASS",
        "engine_authority_sentinel_status": "PASS",
        "narrative_authority_sentinel_status": "PASS",
        "durable_retention_status": "PASS",
    }


def _ui() -> dict:
    return {
        "engine_id": "ENG-EXPLOSIVE-INVESTIGATION",
        "engine_version": "1.0.0",
        "selected_branch_id": "branch-2",
        "chapter_obligation_ids": ["ch-01", "ch-02"],
        "scene_obligation_ids": ["sc-01-01", "sc-02-01"],
        "prompt_verdict_ids": ["prompt-01", "prompt-02"],
        "voice_registry_version": "v1",
    }


def _prompt() -> dict:
    return {
        "prompts_used": [{"prompt_id": "prompt-01"}, {"prompt_id": "prompt-02"}],
        "family_reviews": [{"family_key": "seed_intake"}],
        "final_verdict": "PASS",
        "rollback_snapshot_ids": ["rollback::seed_intake"],
        "prompt_verdict_ids": ["prompt-01", "prompt-02"],
    }


def _truth() -> dict:
    return {
        "final_verdict": "PASS",
        "cross_surface_id_status": "PASS",
    }


def _board() -> dict:
    return {
        "reason_codes": [],
        "reason_code_contract_status": "PASS",
        "cross_surface_id_status": "PASS",
    }


def _retention() -> dict:
    return {
        "durable_output_status": "PASS",
        "no_overwrite_check": {"passed": True},
    }


def test_build_recert_report_passes_with_normalized_contracts() -> None:
    report = build_recert_report(
        _voice(),
        _story(),
        _truth(),
        _ui(),
        _prompt(),
        _board(),
        _retention(),
    )
    assert report["status"] == "PASS"
    assert report["reason_codes"] == []
    assert report["board_consumer_ready_status"] == "PASS"
    assert report["seal_consumer_ready_status"] == "PASS"


def test_build_recert_report_emits_reason_codes_on_cross_surface_failure() -> None:
    broken_ui = dict(_ui(), engine_version="9.9.9")
    report = build_recert_report(
        _voice(),
        _story(),
        _truth(),
        broken_ui,
        _prompt(),
        _board(),
        _retention(),
    )
    assert report["status"] == "FAIL"
    assert "NG-CORR-005" in report["reason_codes"]
