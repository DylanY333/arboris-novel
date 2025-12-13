from __future__ import annotations

import pytest

from app.services.rag.template_ranking_service import TemplateRankingService


def test_taxonomy_weight_mapping_prefers_spec_keys():
    service = TemplateRankingService()
    template_moral = {
        "template_id": "tpl-moral",
        "scene_type": "setup",
        "conflict_features": [{"taxonomy": "moral dilemma", "normalized_score": 0.9, "gate_state": "strong"}],
        "beats": [{"label": "setup"}],
        "source_refs": [{"reliability": 0.5}],
        "quality_score": 0.5,
    }
    template_internal = {
        "template_id": "tpl-internal",
        "scene_type": "setup",
        "conflict_features": [{"taxonomy": "character-vs-self", "normalized_score": 0.9, "gate_state": "strong"}],
        "beats": [{"label": "setup"}],
        "source_refs": [{"reliability": 0.5}],
        "quality_score": 0.5,
    }

    moral = service.score_template(template_moral, context_match_score=0.6)
    internal = service.score_template(template_internal, context_match_score=0.6)

    assert "moral_dilemma" in service.taxonomy_weights
    assert "internal_struggle" in service.taxonomy_weights
    assert moral.subscores.conflict > internal.subscores.conflict


def test_conflict_intensity_penalties_apply_once():
    service = TemplateRankingService()
    base_template = {
        "template_id": "tpl-strong",
        "scene_type": "reveal",
        "conflict_signals": [{"taxonomy": "power-imbalance", "normalized_score": 0.6, "gate_state": "strong"}],
        "beats": [{"label": "setup"}, {"label": "reveal"}],
        "source_refs": [{"reliability": 0.9}],
        "quality_score": 0.7,
    }
    weak_template = {
        **base_template,
        "template_id": "tpl-weak",
        "conflict_signals": [{"taxonomy": "power-imbalance", "normalized_score": 0.6, "gate_state": "weak"}],
    }
    very_weak_template = {
        **base_template,
        "template_id": "tpl-very-weak",
        "conflict_signals": [{"taxonomy": "power-imbalance", "normalized_score": 0.6, "gate_state": "very_weak"}],
    }

    strong = service.score_template(base_template, context_match_score=0.8)
    weak = service.score_template(weak_template, context_match_score=0.8)
    very_weak = service.score_template(very_weak_template, context_match_score=0.8)

    weak_penalties = {p["type"]: p["value"] for p in weak.penalties}
    very_weak_penalties = {p["type"]: p["value"] for p in very_weak.penalties}

    assert "weak_conflict" in weak_penalties and weak_penalties["weak_conflict"] == 10
    assert "very_weak_conflict" in very_weak_penalties and very_weak_penalties["very_weak_conflict"] == 25
    assert weak.score < strong.score
    assert very_weak.score < weak.score


def test_multi_objective_subscores_sum_to_final_score():
    service = TemplateRankingService()
    template = {
        "template_id": "tpl-multi",
        "scene_type": "setup",
        "pattern_features": [{"feature": "hook", "source": "manual"}],
        "intent_features": ["hook", "reversal", "twist", "mystery"],
        "conflict_signals": [{"taxonomy": "power-imbalance", "normalized_score": 0.5, "gate_state": "strong"}],
        "beats": [{"label": "setup"}, {"label": "payoff"}],
        "source_refs": [{"reliability": 0.4}],
        "quality_score": 0.4,
    }

    result = service.score_template(template, intent_features=template["intent_features"], context_match_score=0.2)

    penalty_total = sum(p["value"] for p in result.penalties)
    expected = (
        result.subscores.conflict
        + result.subscores.pattern
        + result.subscores.toon
        + result.subscores.ce
        - penalty_total
    )
    assert result.score == pytest.approx(expected, rel=1e-3)
    assert result.score > 0


def test_output_schema_contains_subscores_and_penalties():
    service = TemplateRankingService()
    template = {
        "template_id": "tpl-schema",
        "scene_type": "reveal",
        "conflict_signals": [{"taxonomy": "betrayal", "normalized_score": 0.7, "gate_state": "strong"}],
        "pattern_features": [{"feature": "betrayal"}],
        "beats": [{"label": "setup"}, {"label": "escalation"}, {"label": "reveal"}],
        "source_refs": [{"reliability": 0.9}],
        "quality_score": 0.8,
    }

    result = service.score_template(template, intent_features=["betrayal"], context_match_score=0.7)
    data = result.model_dump()

    assert {"template_id", "score", "subscores", "penalties", "trace"}.issubset(data.keys())
    assert {"conflict", "pattern", "toon", "ce"}.issubset(data["subscores"].keys())
    assert "applied_penalties" in data  # legacy field retained
    assert isinstance(result.subscores.conflict, float)
    assert isinstance(result.score, float)
