from __future__ import annotations

from app.services.evaluator.return_loop_engine_v1 import evaluate_return_loop_signal_v1
from app.services.story_engine.return_loop_revision_loop_v1 import run_return_loop_revision_loop_v1


def _scene_context() -> dict:
    return {
        "scene_type": "chapter_end",
        "pattern_features": [{"feature": "forward_pressure"}],
        "beats": [{"label": "chapter_turn"}],
        "emotional_valence": {"shape": "rising"},
    }


def test_return_loop_is_deterministic() -> None:
    text = (
        "Mara hid the ledger under her coat. The room went quiet. "
        "Then she left and shut the door behind her."
    )

    first = run_return_loop_revision_loop_v1(text, _scene_context())
    second = run_return_loop_revision_loop_v1(text, _scene_context())

    assert first == second
    assert list(first["evaluation_before"].keys()) == [
        "cliffhanger_strength",
        "unresolved_pressure_continuity",
        "next_chapter_drive",
        "return_loop_signal_density",
        "issues",
        "return_loop_summary",
        "quality_guard",
        "commercial_guard",
        "metrics",
    ]


def test_return_loop_improves_weak_text() -> None:
    text = (
        "Mara hid the ledger under her coat. The room went quiet. "
        "Then she left and shut the door behind her."
    )

    result = run_return_loop_revision_loop_v1(text, _scene_context())

    assert result["revision"]["changed"] is True
    assert result["return_loop_improvement_detected"] is True
    assert result["return_loop_regression_detected"] is False
    assert result["quality_regression_detected"] is False
    assert result["monetization_regression_detected"] is False
    assert result["evaluation_after"]["cliffhanger_strength"] > result["evaluation_before"]["cliffhanger_strength"]
    assert result["evaluation_after"]["next_chapter_drive"] > result["evaluation_before"]["next_chapter_drive"]


def test_return_loop_issue_strategy_mapping_is_explicit() -> None:
    text = (
        "Jon kept the key in his hand while the hallway lights went out. "
        "He knew waiting longer would make the next choice worse, but nobody moved."
    )

    result = run_return_loop_revision_loop_v1(text, _scene_context())
    mapping = result["revision"]["issue_strategy_map"]

    for issue in result["evaluation_before"]["issues"]:
        code = issue["code"]
        assert code in mapping
        if code == "low_unresolved_pressure_continuity":
            assert "extend_unresolved_pressure" in mapping[code]
        if code in {
            "weak_cliffhanger_strength",
            "low_next_chapter_drive",
            "sparse_return_loop_signal_density",
        }:
            assert "tighten_last_line_as_cliffhanger" in mapping[code]


def test_return_loop_stays_bounded_for_strong_text() -> None:
    text = (
        "Storm clouds broke over the harbor. Mara kept the stolen map against her ribs. "
        "If she missed the tide, the debt would come due before dawn. "
        "What waited next would decide who paid the price."
    )

    result = run_return_loop_revision_loop_v1(text, _scene_context())

    assert result["revision"]["changed"] is False
    assert result["revision"]["applied_strategies"] == []
    assert result["quality_regression_detected"] is False
    assert result["monetization_regression_detected"] is False
    assert result["return_loop_regression_detected"] is False


def test_return_loop_preserves_quality_and_monetization_guards() -> None:
    text = (
        "Mara hid the ledger under her coat. The room went quiet. "
        "Then she left and shut the door behind her."
    )

    result = run_return_loop_revision_loop_v1(text, _scene_context())

    assert result["quality_regression_detected"] is False
    assert result["monetization_regression_detected"] is False
    assert result["commercial_after"]["reader_drive_score"] >= result["commercial_before"]["reader_drive_score"]


def test_return_loop_evaluator_schema_is_stable() -> None:
    evaluation = evaluate_return_loop_signal_v1(
        "Lina reached the gate and heard the warning too late.", _scene_context()
    )

    assert list(evaluation.keys()) == [
        "cliffhanger_strength",
        "unresolved_pressure_continuity",
        "next_chapter_drive",
        "return_loop_signal_density",
        "issues",
        "return_loop_summary",
        "quality_guard",
        "commercial_guard",
        "metrics",
    ]
