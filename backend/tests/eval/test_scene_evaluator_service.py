from __future__ import annotations

import pytest

from app.schemas.story_engine import PatternFeatureSignal
from app.services.scene_evaluator_service import SceneEvaluatorService


def test_scene_evaluator_full_mode_produces_breakdown():
    service = SceneEvaluatorService()
    result = service.evaluate_scene(
        scene_text=(
            "Lightning cracked above the harbor. Kai clenched his sword as the warlord advanced, "
            "remembering his sister's smile and the promise he had broken. "
            "He lunged, forcing the duel before the guards could intervene."
        ),
        ce_summary="High-tension duel with betrayal motif",
        ce_signals=["hook", "fast pace", "conflict:betrayal"],
        pattern_features=[PatternFeatureSignal(feature="cliffhanger"), {"feature": "tight-beats"}],
        beats=[{"label": "setup"}, {"label": "clash"}, {"label": "reversal"}],
        emotional_valence={"shape": "rise-fall-rise"},
        scene_type="confrontation",
    )

    assert result.mode == "full"
    assert set(result.scene_scores.keys()) == {
        "hook_strength",
        "pacing_tightness",
        "conflict_intensity",
        "emotional_curve",
        "clarity_coherence",
    }
    assert result.scene_scores["hook_strength"].score == pytest.approx(7.4, rel=0.01)
    assert result.scene_scores["conflict_intensity"].score == pytest.approx(6.2, rel=0.01)
    assert result.overall_score == pytest.approx(74.2, rel=0.01)

    ctx = result.to_evaluator_context()
    assert ctx["mode"] == "full"
    assert "scene_scores" in ctx and "hook_strength" in ctx["scene_scores"]
    assert ctx["scene_scores"]["pacing_tightness"]["rationale"]
    assert ctx["overall_score"] >= 0


def test_scene_evaluator_degraded_without_signals():
    service = SceneEvaluatorService()
    result = service.evaluate_scene(
        scene_text="A calm morning breaks. Birds settle on the empty square. Nothing moves until a distant bell rings once.",
        ce_summary=None,
        ce_signals=None,
        pattern_features=None,
        beats=None,
        emotional_valence=None,
        scene_type=None,
    )

    assert result.mode == "degraded"
    assert "missing_ce_signals" in result.warnings
    assert "missing_toon_signals" in result.warnings
    assert result.scene_scores["hook_strength"].score == pytest.approx(5.1, rel=0.01)
    assert result.scene_scores["emotional_curve"].score == pytest.approx(7.0, rel=0.01)
    assert result.overall_score == pytest.approx(57.6, rel=0.01)
