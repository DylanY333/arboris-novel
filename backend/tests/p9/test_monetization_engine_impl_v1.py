from __future__ import annotations

from app.services.evaluator.monetization_engine_v1 import evaluate_commercial_pull_v1
from app.services.story_engine.monetization_revision_loop_v1 import run_monetization_revision_loop_v1


def _scene_context() -> dict:
    return {
        "scene_type": "chapter_end",
        "pattern_features": [{"feature": "forward_pressure"}],
        "beats": [{"label": "decision"}],
        "emotional_valence": {"shape": "rising"},
    }


def test_monetization_loop_is_deterministic() -> None:
    text = (
        "Mara found the letter and folded it away. She told herself the night could wait. "
        "Then she closed the lamp and went to sleep."
    )

    first = run_monetization_revision_loop_v1(text, _scene_context())
    second = run_monetization_revision_loop_v1(text, _scene_context())

    assert first == second
    assert list(first["evaluation_before"].keys()) == [
        "pay_hook_score",
        "cliffhanger_score",
        "reader_drive_score",
        "emotional_pull_score",
        "commercial_risk_flags",
        "commercial_summary",
        "issues",
        "quality_guard",
        "metrics",
    ]


def test_monetization_loop_improves_weak_commercial_text() -> None:
    text = (
        "Mara found the letter and folded it away. She told herself the night could wait. "
        "Then she closed the lamp and went to sleep."
    )

    result = run_monetization_revision_loop_v1(text, _scene_context())

    assert result["revision"]["changed"] is True
    assert result["commercial_improvement_detected"] is True
    assert result["commercial_regression_detected"] is False
    assert result["quality_regression_detected"] is False
    assert result["evaluation_after"]["cliffhanger_score"] > result["evaluation_before"]["cliffhanger_score"]
    assert result["evaluation_after"]["reader_drive_score"] > result["evaluation_before"]["reader_drive_score"]


def test_monetization_issue_strategy_mapping_is_explicit_for_medium_text() -> None:
    text = (
        "Jon had the ledger in hand, but he still told himself there was time to explain. "
        "The guards outside were getting louder, and he knew one more delay would cost them."
    )

    result = run_monetization_revision_loop_v1(text, _scene_context())
    mapping = result["revision"]["issue_strategy_map"]

    for issue in result["evaluation_before"]["issues"]:
        code = issue["code"]
        assert code in mapping
        if code == "weak_pay_hook":
            assert "append_cost_clause" in mapping[code]
        if code in {"weak_cliffhanger", "low_reader_drive", "over_resolved_closure"}:
            assert "reshape_last_line_as_hook" in mapping[code]


def test_monetization_loop_stays_bounded_for_strong_text() -> None:
    text = (
        "Storm clouds broke over the harbor as Mara kept the stolen map against her ribs. "
        "If she missed the tide, the debt would come due before dawn. "
        "She touched the skiff rope once and looked at the black water. What waited next would decide who paid the price."
    )

    result = run_monetization_revision_loop_v1(text, _scene_context())

    assert result["revision"]["changed"] is False
    assert result["revision"]["applied_strategies"] == []
    assert result["quality_regression_detected"] is False
    assert result["commercial_regression_detected"] is False


def test_monetization_loop_preserves_quality_guards() -> None:
    text = (
        "Mara found the letter and folded it away. She told herself the night could wait. "
        "Then she closed the lamp and went to sleep."
    )

    result = run_monetization_revision_loop_v1(text, _scene_context())

    before_quality = result["quality_before"]
    after_quality = result["quality_after"]
    assert result["quality_regression_detected"] is False
    assert after_quality["ai_trace_score"] <= before_quality["ai_trace_score"] + 0.05


def test_monetization_evaluator_is_schema_stable() -> None:
    evaluation = evaluate_commercial_pull_v1(
        "Lina reached for the door before anyone else could speak.", _scene_context()
    )

    assert list(evaluation.keys()) == [
        "pay_hook_score",
        "cliffhanger_score",
        "reader_drive_score",
        "emotional_pull_score",
        "commercial_risk_flags",
        "commercial_summary",
        "issues",
        "quality_guard",
        "metrics",
    ]
