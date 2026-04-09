from __future__ import annotations

from app.services.evaluator.longform_stabilizer_v1 import evaluate_longform_stability_v1
from app.services.story_engine.longform_stabilizer_revision_loop_v1 import run_longform_stabilizer_v1


def _window_context() -> dict:
    return {
        "scene_type": "chapter_window",
        "primary_character": "Mara",
        "setting_terms": ["harbor"],
    }


def test_longform_stabilizer_is_deterministic() -> None:
    window = [
        "Mara left the harbor archive with the ledger hidden inside her coat.",
        "She crossed the market and tried to forget the debt waiting at the harbor gate.",
        "By nightfall Mara still had not decided who would pay for the missing ledger.",
    ]

    first = run_longform_stabilizer_v1(window, _window_context())
    second = run_longform_stabilizer_v1(window, _window_context())

    assert first == second
    assert list(first["evaluation_before"].keys()) == [
        "world_consistency_across_windows",
        "character_arc_consistency",
        "pacing_stability",
        "anti_collapse_stabilization",
        "issues",
        "longform_summary",
        "chapter_metrics",
        "window_policy",
    ]


def test_longform_stabilizer_improves_weak_window() -> None:
    window = [
        "Mara left town with a ledger.",
        "At noon she met a courier and gave him the package.",
        "Night came and everyone went home.",
    ]

    result = run_longform_stabilizer_v1(window, _window_context())

    assert result["revision"]["changed"] is True
    assert result["chapter_window_stability_pass"] is True
    assert result["longform_regression_detected"] is False
    assert result["prior_phase_regression_detected"] is False
    assert result["evaluation_after"]["anti_collapse_stabilization"] > result["evaluation_before"]["anti_collapse_stabilization"]


def test_longform_issue_strategy_mapping_is_explicit() -> None:
    window = [
        "Mara hid the ledger in a dry locker by the harbor.",
        "The courier waited in silence. Nobody named what the debt would cost.",
        "By night the city looked calm and the chapter ended without pressure.",
    ]

    result = run_longform_stabilizer_v1(window, _window_context())
    mapping = result["revision"]["issue_strategy_map"]

    for issue in result["evaluation_before"]["issues"]:
        code = issue["code"]
        assert code in mapping
        if code == "low_world_consistency_across_windows":
            assert "stitch_setting_anchor" in mapping[code]
        if code == "low_character_arc_consistency":
            assert "reinforce_character_arc_anchor" in mapping[code]
        if code == "unstable_pacing":
            assert "balance_chapter_pacing" in mapping[code]
        if code == "collapse_risk":
            assert "restore_forward_pressure" in mapping[code]


def test_longform_stabilizer_stays_bounded_for_strong_window() -> None:
    window = [
        "Mara kept the stolen ledger under her coat as she crossed the harbor. Before dawn the debt would wake with her.",
        "At the harbor gate Mara refused the easy bargain. The harbor bells carried the same threat into the next hour.",
        "By night Mara still owed the city an answer, and the next chapter would decide who paid before dawn.",
    ]

    result = run_longform_stabilizer_v1(window, _window_context())

    assert result["revision"]["changed"] is False
    assert result["revision"]["applied_strategies"] == []
    assert result["prior_phase_regression_detected"] is False
    assert result["longform_regression_detected"] is False


def test_longform_stabilizer_preserves_prior_phase_guards() -> None:
    window = [
        "Mara left town with a ledger.",
        "At noon she met a courier and gave him the package.",
        "Night came and everyone went home.",
    ]

    result = run_longform_stabilizer_v1(window, _window_context())

    assert result["prior_phase_regression_detected"] is False
    assert result["evaluation_after"]["pacing_stability"] >= result["evaluation_before"]["pacing_stability"]


def test_longform_evaluator_schema_is_stable() -> None:
    evaluation = evaluate_longform_stability_v1(
        [
            "Mara reached the harbor before dawn.",
            "She kept the debt ledger hidden while the harbor bells rang.",
        ],
        _window_context(),
    )

    assert list(evaluation.keys()) == [
        "world_consistency_across_windows",
        "character_arc_consistency",
        "pacing_stability",
        "anti_collapse_stabilization",
        "issues",
        "longform_summary",
        "chapter_metrics",
        "window_policy",
    ]
