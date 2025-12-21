from __future__ import annotations

from app.services.evaluator.scene_quality_predictor_v1 import predict_scene_quality_v1


def test_quality_predictor_happy_path_deterministic():
    ctx = {"scene_scores": [0.8, 0.6, 0.4]}
    out1 = predict_scene_quality_v1(evaluator_context=ctx, pattern_fit_score=0.5)
    out2 = predict_scene_quality_v1(evaluator_context=ctx, pattern_fit_score=0.5)
    assert out1 == out2
    assert 0.0 <= out1["quality_score"] <= 1.0
    assert "rationale" in out1
    assert "weights" in out1


def test_quality_predictor_missing_inputs_degrades_to_0_1_range():
    out = predict_scene_quality_v1(evaluator_context=None, pattern_fit_score=None)
    assert 0.0 <= out["quality_score"] <= 1.0
    assert isinstance(out["rationale"], str)


def test_quality_predictor_accepts_0_100_scale():
    ctx = {"scene_scores": [80, 60, 40]}
    out = predict_scene_quality_v1(evaluator_context=ctx, pattern_fit_score=50)
    assert 0.0 <= out["quality_score"] <= 1.0
