from __future__ import annotations

import pytest

from app.services.evaluator.scene_evaluator_v1 import SceneEvaluatorV1


@pytest.fixture()
def evaluator() -> SceneEvaluatorV1:
    return SceneEvaluatorV1()


def test_scene_evaluator_v1_full_input(evaluator: SceneEvaluatorV1) -> None:
    scene_input = {
        "text": (
            "Thunder cracked over the market. Mara darts between stalls with a stolen map, heart hammering. "
            "Guards shout as she vaults a cart and slides into a narrow alley. "
            "She grips the map and vows not to be taken before reaching the harbor lights."
        ),
        "ce_summary": "High tension chase",
        "ce_signals": ["hook", "conflict", "fast pace"],
        "pattern_features": [{"feature": "tight-beats"}],
        "beats": [{"label": "setup"}, {"label": "chase"}, {"label": "cliff"}],
        "emotional_valence": {"shape": "rise-fall"},
        "metadata": {"partial_beats": False},
        "scene_type": "chase",
    }

    result = evaluator.evaluate(scene_input)
    assert result.mode == "full"
    assert set(result.scene_scores.keys()) == {
        "hook_strength",
        "pacing_tightness",
        "conflict_intensity",
        "emotional_curve",
        "clarity_coherence",
    }

    assert result.scene_scores["hook_strength"].score == pytest.approx(5.5, rel=0.01)
    assert result.scene_scores["pacing_tightness"].score == pytest.approx(7.2, rel=0.01)
    assert result.scene_scores["conflict_intensity"].score == pytest.approx(4.1, rel=0.01)
    assert result.scene_scores["emotional_curve"].score == pytest.approx(3.8, rel=0.01)
    assert result.scene_scores["clarity_coherence"].score == pytest.approx(5.3, rel=0.01)
    assert result.overall_score == pytest.approx(52.1, rel=0.01)

    ctx = result.to_evaluator_context()
    assert ctx["overall_score"] == pytest.approx(52.1, rel=0.01)
    assert ctx["mode"] == "full"
    assert set(ctx["scene_scores"].keys()) == {
        "hook_strength",
        "pacing_tightness",
        "conflict_intensity",
        "emotional_curve",
        "clarity_coherence",
    }
    assert ctx["scene_scores"]["pacing_tightness"]["evidence"] == ["paragraphs compact"]
    assert ctx["rubric_refs"] == ["scene_evaluator_spec_v1"]


def test_scene_evaluator_v1_degraded_missing_optional(evaluator: SceneEvaluatorV1) -> None:
    scene_input = {
        "text": "A lone candle burns on the table. The room is silent and waiting.",
        "ce_summary": None,
        "ce_signals": None,
        "pattern_features": None,
        "beats": None,
        "emotional_valence": None,
        "metadata": {},
        "scene_type": None,
    }

    result = evaluator.evaluate(scene_input)
    assert result.mode == "degraded"
    assert "missing_ce_signals" in result.warnings
    assert "missing_toon_signals" in result.warnings

    assert result.scene_scores["hook_strength"].score == pytest.approx(5.0, rel=0.01)
    assert result.scene_scores["pacing_tightness"].score == pytest.approx(6.2, rel=0.01)
    assert result.scene_scores["conflict_intensity"].score == pytest.approx(2.0, rel=0.01)
    assert result.scene_scores["emotional_curve"].score == pytest.approx(2.5, rel=0.01)
    assert result.scene_scores["clarity_coherence"].score == pytest.approx(4.4, rel=0.01)
    assert result.overall_score == pytest.approx(40.7, rel=0.01)

    ctx = result.to_evaluator_context()
    assert ctx["mode"] == "degraded"
    assert ctx["scene_scores"]["emotional_curve"]["rationale"]
    assert ctx["overall_score"] == pytest.approx(40.7, rel=0.01)


def test_scene_evaluator_v1_evaluator_context_schema_ordering(evaluator: SceneEvaluatorV1) -> None:
    scene_input = {
        "text": (
            "The lab hums quietly. Dana calibrates the core module while alarms stay silent. "
            "A single red diode flickers to life as she locks in the final component."
        ),
        "ce_summary": "Quiet tension during assembly",
        "ce_signals": ["hook", "precision"],
        "pattern_features": [{"feature": "setup"}, {"feature": "steady"}],
        "beats": [{"label": "setup"}, {"label": "choice"}],
        "emotional_valence": {"trajectory": "rise"},
        "metadata": {"partial_beats": False},
        "scene_type": "setup",
    }

    result = evaluator.evaluate(scene_input)
    ctx_first = evaluator.to_evaluator_context(result)
    ctx_second = evaluator.to_evaluator_context(result)

    assert ctx_first == ctx_second
    assert list(ctx_first.keys()) == [
        "overall_score",
        "scene_scores",
        "mode",
        "warnings",
        "rubric_refs",
        "suggested_edits",
        "inputs_used",
    ]
    assert list(ctx_first["scene_scores"].keys()) == [
        "clarity_coherence",
        "conflict_intensity",
        "emotional_curve",
        "hook_strength",
        "pacing_tightness",
    ]
    for dimension in ctx_first["scene_scores"].values():
        assert set(dimension.keys()) == {"score", "rationale", "evidence"}
        assert isinstance(dimension["evidence"], list)
    assert list(ctx_first["inputs_used"].keys()) == [
        "beat_count",
        "ce_signals",
        "ce_summary_present",
        "emotional_valence",
        "partial_beats",
        "pattern_features",
        "scene_type",
    ]
    assert ctx_first["inputs_used"]["ce_signals"] == ["hook", "precision"]
    assert ctx_first["warnings"] == []


def test_scene_evaluator_v1_deterministic(evaluator: SceneEvaluatorV1) -> None:
    scene_input = {
        "text": "Ships crowd the harbor as the storm closes in. Sailors shout orders and tie every line.",
        "ce_summary": "Crowded harbor before the storm",
        "ce_signals": ["pace steady"],
        "pattern_features": [{"feature": "harbor"}],
        "beats": [{"label": "setup"}],
        "emotional_valence": {"shape": "rise"},
        "metadata": {},
        "scene_type": "setup",
    }

    first = evaluator.evaluate(scene_input)
    second = evaluator.evaluate(scene_input)

    assert first.model_dump() == second.model_dump()
