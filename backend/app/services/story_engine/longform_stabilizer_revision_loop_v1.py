from __future__ import annotations

from typing import Any, Dict, List, Mapping, Optional, Sequence

from app.services.evaluator.longform_stabilizer_v1 import evaluate_longform_stability_v1
from app.services.evaluator.monetization_engine_v1 import evaluate_commercial_pull_v1
from app.services.evaluator.quality_engine_v1 import evaluate_text_quality
from app.services.evaluator.return_loop_engine_v1 import evaluate_return_loop_signal_v1


def run_longform_stabilizer_v1(
    chapter_window: Sequence[str] | str,
    context: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    chapters = _normalize_window(chapter_window)
    evaluation_before = evaluate_longform_stability_v1(chapters, context)
    revision = apply_longform_stabilizer_revision_v1(chapters, evaluation_before, context)
    evaluation_after = evaluate_longform_stability_v1(revision["revised_window"], context)
    regression = _prior_phase_regression_detected(chapters, revision["revised_window"], context)
    return {
        "input_window": chapters,
        "evaluation_before": evaluation_before,
        "revision": revision,
        "evaluation_after": evaluation_after,
        "chapter_window_stability_pass": _longform_improved(evaluation_before, evaluation_after),
        "longform_regression_detected": _longform_regression(evaluation_before, evaluation_after),
        "prior_phase_regression_detected": regression,
    }


def apply_longform_stabilizer_revision_v1(
    chapter_window: Sequence[str] | str,
    evaluation: Mapping[str, Any],
    context: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    chapters = _normalize_window(chapter_window)
    issue_codes = _issue_codes(evaluation.get("issues"))
    if not chapters or not issue_codes:
        return _unchanged_payload(chapters, issue_codes)
    if _should_skip_revision(issue_codes, evaluation):
        return _unchanged_payload(chapters, issue_codes)

    revised = list(chapters)
    strategies: List[str] = []
    issue_strategy_map: Dict[str, List[str]] = {code: [] for code in issue_codes}
    setting_anchor = str(((context or {}).get("setting_terms") or ["harbor"])[:1][0]).strip()
    primary_character = str((context or {}).get("primary_character", "Mara")).strip()

    if "low_world_consistency_across_windows" in issue_codes:
        revised = [_ensure_anchor(chapter, setting_anchor) for chapter in revised]
        _append_strategy(strategies, issue_strategy_map, "stitch_setting_anchor", ("low_world_consistency_across_windows",))

    if "low_character_arc_consistency" in issue_codes:
        revised = [_ensure_character_anchor(chapter, primary_character) for chapter in revised]
        _append_strategy(strategies, issue_strategy_map, "reinforce_character_arc_anchor", ("low_character_arc_consistency",))

    if "collapse_risk" in issue_codes:
        revised = [_reinforce_forward_pressure(chapter, context) for chapter in revised]
        _append_strategy(strategies, issue_strategy_map, "restore_forward_pressure", ("collapse_risk",))

    if "unstable_pacing" in issue_codes:
        candidate_evaluation = evaluate_longform_stability_v1(revised, context)
        if any(issue.get("code") == "unstable_pacing" for issue in candidate_evaluation.get("issues", [])):
            revised = _stabilize_pacing(revised, context)
        _append_strategy(strategies, issue_strategy_map, "balance_chapter_pacing", ("unstable_pacing",))

    if _prior_phase_regression_detected(chapters, revised, context):
        return {
            **_unchanged_payload(chapters, issue_codes),
            "guard_reverted": True,
        }

    changed = revised != chapters
    return {
        "revised_window": revised,
        "applied_strategies": strategies,
        "issue_strategy_map": {code: issue_strategy_map.get(code, []) for code in issue_codes},
        "delta_summary": (
            f"changed={str(changed).lower()}; strategies={','.join(strategies) or 'none'}; "
            f"chapter_count={len(revised)}"
        ),
        "changed": changed,
        "guard_reverted": False,
    }


def _normalize_window(chapter_window: Sequence[str] | str) -> List[str]:
    if isinstance(chapter_window, str):
        text = chapter_window.strip()
        return [text] if text else []
    return [str(chapter).strip() for chapter in chapter_window if str(chapter or "").strip()]


def _issue_codes(raw_issues: Any) -> List[str]:
    issues: List[str] = []
    if not isinstance(raw_issues, Sequence) or isinstance(raw_issues, (str, bytes)):
        return issues
    for issue in raw_issues:
        if not isinstance(issue, Mapping):
            continue
        code = str(issue.get("code", "")).strip()
        if code and code not in issues:
            issues.append(code)
    return issues


def _unchanged_payload(chapters: Sequence[str], issue_codes: Sequence[str]) -> Dict[str, Any]:
    return {
        "revised_window": list(chapters),
        "applied_strategies": [],
        "issue_strategy_map": {code: [] for code in issue_codes},
        "delta_summary": "changed=false; strategies=none",
        "changed": False,
        "guard_reverted": False,
    }


def _should_skip_revision(issue_codes: Sequence[str], evaluation: Mapping[str, Any]) -> bool:
    if not issue_codes:
        return True
    chapter_metrics = evaluation.get("chapter_metrics")
    if isinstance(chapter_metrics, Sequence) and _looks_stable_enough(chapter_metrics, evaluation):
        return True
    return (
        float(evaluation.get("world_consistency_across_windows", 0.0) or 0.0) >= 0.70
        and float(evaluation.get("character_arc_consistency", 0.0) or 0.0) >= 0.70
        and float(evaluation.get("pacing_stability", 0.0) or 0.0) >= 0.64
        and float(evaluation.get("anti_collapse_stabilization", 0.0) or 0.0) >= 0.66
    )


def _looks_stable_enough(chapter_metrics: Sequence[Mapping[str, Any]], evaluation: Mapping[str, Any]) -> bool:
    if not chapter_metrics:
        return False
    signal_floor = min(
        max(
            float(metric["return_loop_guard"]["next_chapter_drive"]),
            float(metric["return_loop_guard"]["return_loop_signal_density"]),
        )
        for metric in chapter_metrics
    )
    return (
        "low_character_arc_consistency" not in _issue_codes(evaluation.get("issues"))
        and float(evaluation.get("character_arc_consistency", 0.0) or 0.0) >= 0.95
        and float(evaluation.get("world_consistency_across_windows", 0.0) or 0.0) >= 0.55
        and float(evaluation.get("pacing_stability", 0.0) or 0.0) >= 0.48
        and float(evaluation.get("anti_collapse_stabilization", 0.0) or 0.0) >= 0.34
        and signal_floor >= 0.25
    )


def _ensure_anchor(chapter: str, anchor: str) -> str:
    lowered = chapter.lower()
    if anchor.lower() in lowered:
        return chapter
    return f"{chapter.rstrip()} The {anchor} still held the same pressure around every choice."


def _ensure_character_anchor(chapter: str, primary_character: str) -> str:
    if primary_character.lower() in chapter.lower():
        return chapter
    return f"{primary_character} kept the thread of that choice with them. {chapter.rstrip()}"


def _stabilize_pacing(chapters: Sequence[str], context: Optional[Mapping[str, Any]] = None) -> List[str]:
    revised = list(chapters)
    lengths = [len(chapter.split()) for chapter in chapters]
    if not lengths:
        return revised
    average = sum(lengths) / float(len(lengths))
    for index, chapter in enumerate(revised):
        if len(chapter.split()) + 6 < average:
            revised[index] = _reinforce_forward_pressure(chapter, context)
    return revised


def _reinforce_forward_pressure(chapter: str, context: Optional[Mapping[str, Any]] = None) -> str:
    lowered = chapter.lower()
    if "next chapter" in lowered or "before dawn" in lowered or "not finished" in lowered:
        return chapter
    if _chapter_has_forward_pressure(chapter, context):
        return chapter
    return f"{chapter.rstrip()} Before dawn, the debt would have to be answered."


def _chapter_has_forward_pressure(chapter: str, context: Optional[Mapping[str, Any]]) -> bool:
    commercial = evaluate_commercial_pull_v1(chapter, context)
    return_loop = evaluate_return_loop_signal_v1(chapter, context)
    return (
        float(commercial["reader_drive_score"]) >= 0.08
        or float(return_loop["next_chapter_drive"]) >= 0.12
    )


def _append_strategy(
    strategies: List[str],
    issue_strategy_map: Dict[str, List[str]],
    strategy: str,
    issue_codes: Sequence[str],
) -> None:
    if strategy not in strategies:
        strategies.append(strategy)
    for code in issue_codes:
        mapped = issue_strategy_map.setdefault(code, [])
        if strategy not in mapped:
            mapped.append(strategy)


def _longform_total(evaluation: Mapping[str, Any]) -> float:
    return (
        float(evaluation.get("world_consistency_across_windows", 0.0) or 0.0)
        + float(evaluation.get("character_arc_consistency", 0.0) or 0.0)
        + float(evaluation.get("pacing_stability", 0.0) or 0.0)
        + float(evaluation.get("anti_collapse_stabilization", 0.0) or 0.0)
    )


def _longform_improved(before: Mapping[str, Any], after: Mapping[str, Any]) -> bool:
    if len(after.get("issues", [])) < len(before.get("issues", [])):
        return True
    return _longform_total(after) > _longform_total(before)


def _longform_regression(before: Mapping[str, Any], after: Mapping[str, Any]) -> bool:
    if len(after.get("issues", [])) > len(before.get("issues", [])):
        return True
    return _longform_total(after) + 0.01 < _longform_total(before)


def _prior_phase_regression_detected(
    before_window: Sequence[str],
    after_window: Sequence[str],
    context: Optional[Mapping[str, Any]],
) -> bool:
    for before, after in zip(before_window, after_window):
        quality_before = evaluate_text_quality(before, context)
        quality_after = evaluate_text_quality(after, context)
        if float(quality_after["coherence_score"]) + 0.02 < float(quality_before["coherence_score"]):
            return True
        if float(quality_after["readability"]) + 0.02 < float(quality_before["readability"]):
            return True
        monetization_before = evaluate_commercial_pull_v1(before, context)
        monetization_after = evaluate_commercial_pull_v1(after, context)
        if float(monetization_after["reader_drive_score"]) + 0.02 < float(monetization_before["reader_drive_score"]):
            return True
        return_loop_before = evaluate_return_loop_signal_v1(before, context)
        return_loop_after = evaluate_return_loop_signal_v1(after, context)
        if float(return_loop_after["next_chapter_drive"]) + 0.02 < float(return_loop_before["next_chapter_drive"]):
            return True
    return False


__all__ = ["apply_longform_stabilizer_revision_v1", "run_longform_stabilizer_v1"]
