from __future__ import annotations

from app.services.evaluator.quality_engine_v1 import evaluate_text_quality
from app.services.story_engine.quality_revision_loop_v1 import apply_revision, run_quality_revision_loop


def _scene_context() -> dict:
    return {
        "scene_type": "reveal",
        "pattern_features": [{"feature": "setup"}],
        "beats": [{"label": "setup"}],
        "emotional_valence": {"shape": "rise"},
    }


def test_quality_engine_loop_is_deterministic() -> None:
    text = (
        "Lena walked into the room and started to explain the route, and in that moment "
        "it seemed that everyone became quiet, and the crew couldn't help but trade careful "
        "looks because nobody wanted to name the risk out loud."
    )

    first = run_quality_revision_loop(text, _scene_context())
    second = run_quality_revision_loop(text, _scene_context())

    assert first == second
    assert list(first["evaluation_before"].keys()) == [
        "coherence_score",
        "hook_strength",
        "ai_trace_score",
        "readability",
        "issues",
        "scene_mode",
        "warnings",
        "scene_evaluator_context",
        "metrics",
    ]


def test_quality_engine_loop_improves_flagged_text() -> None:
    text = (
        "Lena walked into the room and started to explain the route, and in that moment "
        "it seemed that everyone became quiet, and the crew couldn't help but trade careful "
        "looks because nobody wanted to name the risk out loud."
    )

    result = run_quality_revision_loop(text, _scene_context())

    before = result["evaluation_before"]
    after = result["evaluation_after"]
    revision = result["revision"]

    assert revision["changed"] is True
    assert "trim_ai_trace_phrases" in revision["applied_strategies"]
    assert "tighten_sentence_flow" in revision["applied_strategies"]
    assert "tighten_opening_hook" in revision["applied_strategies"]
    assert after["ai_trace_score"] < before["ai_trace_score"]
    assert after["readability"] > before["readability"]
    assert after["hook_strength"] > before["hook_strength"]
    assert result["improvement_detected"] is True
    assert result["regression_detected"] is False


def test_quality_engine_revision_stays_bounded_for_strong_text() -> None:
    text = (
        "Storm clouds broke over the harbor. Mara vaulted the rail and kept the stolen map close. "
        "Guards shouted behind her, but she reached the skiff before the first shot."
    )

    result = run_quality_revision_loop(text, _scene_context())

    assert result["revision"]["changed"] is False
    assert result["revision"]["applied_strategies"] == []
    assert result["revision"]["revised_text"] == text
    assert result["evaluation_before"] == result["evaluation_after"]
    assert result["regression_detected"] is False


def test_quality_engine_issue_to_strategy_mapping_is_explicit() -> None:
    text = (
        "Jon looked at the ledger and began to explain the delay, and in that moment "
        "it seemed that the room lost focus because every answer started to sound the same."
    )

    evaluation = evaluate_text_quality(text, _scene_context())
    revision = apply_revision(text, evaluation)
    mapping = revision["issue_strategy_map"]

    for issue in evaluation["issues"]:
        code = issue["code"]
        assert code in mapping
        if code == "weak_hook":
            assert mapping[code] == ["tighten_opening_hook"]
        if code == "ai_trace_phrasing":
            assert "trim_ai_trace_phrases" in mapping[code]
        if code in {"readability_drag", "coherence_gap"}:
            assert "tighten_sentence_flow" in mapping[code]
