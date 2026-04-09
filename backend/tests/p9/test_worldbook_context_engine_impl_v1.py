from __future__ import annotations

from app.services.evaluator.worldbook_context_engine_v1 import evaluate_worldbook_context_pack_v1
from app.services.story_engine.worldbook_context_packer_v1 import run_worldbook_context_engine_v1


def _context() -> dict:
    return {
        "focus_terms": ["ledger", "harbor", "debt"],
        "setting_terms": ["harbor"],
        "character_names": ["Mara"],
        "preferred_entity_types": ["character", "location", "item"],
        "max_context_items": 3,
    }


def _candidates() -> list[dict]:
    return [
        {
            "id": "faction-quiet-market",
            "entity_type": "faction",
            "name": "Quiet Market Council",
            "summary": "Regulates stall taxes far from the harbor debt dispute.",
            "tags": ["market", "tax"],
        },
        {
            "id": "concept-sunrise-ritual",
            "entity_type": "concept",
            "name": "Sunrise Ritual",
            "summary": "A ceremonial routine with no bearing on Mara or the ledger.",
            "tags": ["ritual"],
        },
        {
            "id": "char-mara",
            "entity_type": "character",
            "name": "Mara",
            "summary": "Courier trapped by a harbor debt after stealing the ledger.",
            "tags": ["debt", "ledger", "harbor"],
        },
        {
            "id": "loc-harbor-gate",
            "entity_type": "location",
            "name": "Harbor Gate",
            "summary": "Checkpoint where unpaid debt is collected before dawn.",
            "tags": ["harbor", "gate", "debt"],
        },
        {
            "id": "item-ledger",
            "entity_type": "item",
            "name": "Debt Ledger",
            "summary": "Record book that can expose who owes the harbor syndicate.",
            "tags": ["ledger", "harbor"],
        },
    ]


def test_worldbook_context_engine_is_deterministic() -> None:
    scene = "Mara reached the harbor gate with the ledger hidden under her coat before dawn."
    first = run_worldbook_context_engine_v1(scene, _candidates(), _context())
    second = run_worldbook_context_engine_v1(scene, _candidates(), _context())

    assert first == second
    assert list(first["evaluation_before"].keys()) == [
        "candidate_count",
        "bounded_pack_size",
        "relevance_score",
        "precision_score",
        "selected_ids",
        "issues",
        "context_summary",
        "ranked_candidates",
    ]


def test_worldbook_context_engine_improves_relevance_on_noisy_input() -> None:
    scene = "Mara reached the harbor gate with the ledger hidden under her coat before dawn."
    result = run_worldbook_context_engine_v1(scene, _candidates(), _context())

    assert result["bounded_pack_assembly_pass"] is True
    assert result["relevance_improvement_observable"] is True
    assert result["story_quality_regression_detected"] is False
    assert result["prior_phase_regression_detected"] is False
    assert result["evaluation_after"]["relevance_score"] > result["evaluation_before"]["relevance_score"]
    assert result["context_pack"]["selected_ids"] == ["char-mara", "loc-harbor-gate", "item-ledger"]


def test_worldbook_context_engine_stays_bounded_for_strong_pack() -> None:
    scene = "Mara reached the harbor gate with the ledger hidden under her coat before dawn."
    strong_candidates = _candidates()[2:]
    result = run_worldbook_context_engine_v1(scene, strong_candidates, _context())

    assert result["bounded_pack_assembly_pass"] is True
    assert result["story_quality_regression_detected"] is False
    assert result["prior_phase_regression_detected"] is False
    assert result["evaluation_after"]["selected_ids"] == ["char-mara", "loc-harbor-gate", "item-ledger"]


def test_worldbook_context_engine_respects_pack_limit() -> None:
    scene = "Mara reached the harbor gate with the ledger hidden under her coat before dawn."
    context = dict(_context())
    context["max_context_items"] = 2
    result = run_worldbook_context_engine_v1(scene, _candidates(), context)

    assert result["bounded_pack_assembly_pass"] is True
    assert len(result["context_pack"]["selected_candidates"]) == 2
    assert result["context_pack"]["selected_ids"] == ["char-mara", "loc-harbor-gate"]


def test_worldbook_context_evaluator_schema_is_stable() -> None:
    scene = "Mara reached the harbor gate with the ledger hidden under her coat before dawn."
    evaluation = evaluate_worldbook_context_pack_v1(scene, _candidates()[2:], _context())

    assert list(evaluation.keys()) == [
        "candidate_count",
        "bounded_pack_size",
        "relevance_score",
        "precision_score",
        "selected_ids",
        "issues",
        "context_summary",
        "ranked_candidates",
    ]
