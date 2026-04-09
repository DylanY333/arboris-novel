from __future__ import annotations

import re
from typing import Any, Dict, List, Mapping, Optional, Sequence

from app.services.evaluator.monetization_engine_v1 import evaluate_commercial_pull_v1
from app.services.evaluator.quality_engine_v1 import evaluate_text_quality
from app.services.evaluator.return_loop_engine_v1 import evaluate_return_loop_signal_v1


def apply_return_loop_revision_v1(
    text: str,
    evaluation: Mapping[str, Any],
    context: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    original = (text or "").strip()
    issue_codes = _issue_codes(evaluation.get("issues"))
    if not original or not issue_codes:
        return _unchanged_payload(original, issue_codes)

    quality_before = evaluate_text_quality(original, context)
    commercial_before = evaluate_commercial_pull_v1(original, context)
    if _should_skip_revision(issue_codes, quality_before, commercial_before, evaluation):
        return _unchanged_payload(original, issue_codes)

    sentences = _split_sentences(original)
    if not sentences:
        return _unchanged_payload(original, issue_codes)

    strategies: List[str] = []
    issue_strategy_map: Dict[str, List[str]] = {code: [] for code in issue_codes}

    if "low_unresolved_pressure_continuity" in issue_codes and len(sentences) >= 2:
        updated = _extend_pressure_bridge(sentences[-2])
        if updated != sentences[-2]:
            sentences[-2] = updated
            _append_strategy(
                strategies,
                issue_strategy_map,
                "extend_unresolved_pressure",
                ("low_unresolved_pressure_continuity",),
            )

    if any(
        code in issue_codes
        for code in (
            "weak_cliffhanger_strength",
            "low_next_chapter_drive",
            "sparse_return_loop_signal_density",
        )
    ):
        updated = _reshape_last_line_as_cliffhanger(sentences[-1])
        if updated != sentences[-1]:
            sentences[-1] = updated
            target_codes = tuple(
                code
                for code in (
                    "weak_cliffhanger_strength",
                    "low_next_chapter_drive",
                    "sparse_return_loop_signal_density",
                )
                if code in issue_codes
            )
            _append_strategy(
                strategies,
                issue_strategy_map,
                "tighten_last_line_as_cliffhanger",
                target_codes,
            )

    revised = _join_sentences(sentences)
    quality_after = evaluate_text_quality(revised, context)
    commercial_after = evaluate_commercial_pull_v1(revised, context)
    if _quality_regression_detected(quality_before, quality_after) or _commercial_regression(
        commercial_before, commercial_after
    ):
        return {
            **_unchanged_payload(original, issue_codes),
            "guard_reverted": True,
        }

    changed = revised != original
    return {
        "revised_text": revised,
        "applied_strategies": strategies,
        "issue_strategy_map": {code: issue_strategy_map.get(code, []) for code in issue_codes},
        "delta_summary": (
            f"changed={str(changed).lower()}; strategies={','.join(strategies) or 'none'}; "
            f"chars_delta={len(revised) - len(original)}"
        ),
        "changed": changed,
        "guard_reverted": False,
    }


def run_return_loop_revision_loop_v1(text: str, context: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    evaluation_before = evaluate_return_loop_signal_v1(text, context)
    quality_before = evaluate_text_quality(text, context)
    commercial_before = evaluate_commercial_pull_v1(text, context)
    revision = apply_return_loop_revision_v1(text, evaluation_before, context)
    evaluation_after = evaluate_return_loop_signal_v1(revision["revised_text"], context)
    quality_after = evaluate_text_quality(revision["revised_text"], context)
    commercial_after = evaluate_commercial_pull_v1(revision["revised_text"], context)
    return {
        "input_text": (text or "").strip(),
        "evaluation_before": evaluation_before,
        "revision": revision,
        "evaluation_after": evaluation_after,
        "quality_before": quality_before,
        "quality_after": quality_after,
        "commercial_before": commercial_before,
        "commercial_after": commercial_after,
        "return_loop_improvement_detected": _return_loop_improved(evaluation_before, evaluation_after),
        "return_loop_regression_detected": _return_loop_regression(evaluation_before, evaluation_after),
        "quality_regression_detected": _quality_regression_detected(quality_before, quality_after),
        "monetization_regression_detected": _commercial_regression(commercial_before, commercial_after),
    }


def _unchanged_payload(text: str, issue_codes: Sequence[str]) -> Dict[str, Any]:
    return {
        "revised_text": text,
        "applied_strategies": [],
        "issue_strategy_map": {code: [] for code in issue_codes},
        "delta_summary": "changed=false; strategies=none; chars_delta=0",
        "changed": False,
        "guard_reverted": False,
    }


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


def _split_sentences(text: str) -> List[str]:
    parts = re.findall(r"[^.!?！？。]+[.!?！？。]?", text or "")
    return [part.strip() for part in parts if part.strip()]


def _join_sentences(parts: Sequence[str]) -> str:
    return " ".join(part.strip() for part in parts if part.strip()).strip()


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


def _extend_pressure_bridge(sentence: str) -> str:
    lowered = sentence.lower()
    if "still" in lowered or "not yet" in lowered or "before" in lowered:
        return sentence
    stripped = sentence.rstrip(".!?！？。")
    return f"{stripped}. Nothing about that choice had finished yet."


def _reshape_last_line_as_cliffhanger(sentence: str) -> str:
    lowered = sentence.lower()
    if "still no safe choice" in lowered or "the next move would come" in lowered:
        return sentence
    stripped = sentence.rstrip(".!?！？。")
    return f"{stripped}. The next move would come before anyone could rest, and there was still no safe choice."


def _should_skip_revision(
    issue_codes: Sequence[str],
    quality: Mapping[str, Any],
    commercial: Mapping[str, Any],
    return_loop: Mapping[str, Any],
) -> bool:
    if not issue_codes:
        return True
    if issue_codes == ["over_twist_risk"]:
        return True
    if _already_has_strong_return_loop_shape(issue_codes, quality, commercial, return_loop):
        return True
    return (
        float(quality.get("hook_strength", 0.0) or 0.0) >= 0.70
        and float(quality.get("coherence_score", 0.0) or 0.0) >= 0.70
        and float(quality.get("readability", 0.0) or 0.0) >= 0.64
        and float(quality.get("ai_trace_score", 0.0) or 0.0) <= 0.12
        and float(commercial.get("cliffhanger_score", 0.0) or 0.0) >= 0.58
        and float(commercial.get("reader_drive_score", 0.0) or 0.0) >= 0.58
        and float(return_loop.get("cliffhanger_strength", 0.0) or 0.0) >= 0.60
        and float(return_loop.get("unresolved_pressure_continuity", 0.0) or 0.0) >= 0.58
        and float(return_loop.get("next_chapter_drive", 0.0) or 0.0) >= 0.58
        and float(return_loop.get("return_loop_signal_density", 0.0) or 0.0) >= 0.56
    )


def _already_has_strong_return_loop_shape(
    issue_codes: Sequence[str],
    quality: Mapping[str, Any],
    commercial: Mapping[str, Any],
    return_loop: Mapping[str, Any],
) -> bool:
    narrowed_issue_set = set(issue_codes)
    if not narrowed_issue_set:
        return False
    if not narrowed_issue_set.issubset(
        {
            "low_unresolved_pressure_continuity",
            "low_next_chapter_drive",
        }
    ):
        return False
    return (
        float(return_loop.get("cliffhanger_strength", 0.0) or 0.0) >= 0.60
        and float(return_loop.get("return_loop_signal_density", 0.0) or 0.0) >= 0.70
        and float(commercial.get("pay_hook_score", 0.0) or 0.0) >= 0.55
        and float(commercial.get("cliffhanger_score", 0.0) or 0.0) >= 0.40
        and float(quality.get("hook_strength", 0.0) or 0.0) >= 0.60
        and float(quality.get("ai_trace_score", 0.0) or 0.0) <= 0.12
    )


def _return_loop_total(evaluation: Mapping[str, Any]) -> float:
    return (
        float(evaluation.get("cliffhanger_strength", 0.0) or 0.0)
        + float(evaluation.get("unresolved_pressure_continuity", 0.0) or 0.0)
        + float(evaluation.get("next_chapter_drive", 0.0) or 0.0)
        + float(evaluation.get("return_loop_signal_density", 0.0) or 0.0)
    )


def _return_loop_improved(before: Mapping[str, Any], after: Mapping[str, Any]) -> bool:
    if len(after.get("issues", [])) < len(before.get("issues", [])):
        return True
    return _return_loop_total(after) > _return_loop_total(before)


def _return_loop_regression(before: Mapping[str, Any], after: Mapping[str, Any]) -> bool:
    if len(after.get("issues", [])) > len(before.get("issues", [])):
        return True
    return _return_loop_total(after) + 0.01 < _return_loop_total(before)


def _commercial_total(evaluation: Mapping[str, Any]) -> float:
    return (
        float(evaluation.get("pay_hook_score", 0.0) or 0.0)
        + float(evaluation.get("cliffhanger_score", 0.0) or 0.0)
        + float(evaluation.get("reader_drive_score", 0.0) or 0.0)
        + float(evaluation.get("emotional_pull_score", 0.0) or 0.0)
    )


def _commercial_regression(before: Mapping[str, Any], after: Mapping[str, Any]) -> bool:
    if len(after.get("issues", [])) > len(before.get("issues", [])):
        return True
    return _commercial_total(after) + 0.01 < _commercial_total(before)


def _quality_regression_detected(before: Mapping[str, Any], after: Mapping[str, Any]) -> bool:
    if float(after.get("hook_strength", 0.0) or 0.0) + 0.05 < float(before.get("hook_strength", 0.0) or 0.0):
        return True
    if float(after.get("coherence_score", 0.0) or 0.0) + 0.05 < float(before.get("coherence_score", 0.0) or 0.0):
        return True
    if float(after.get("readability", 0.0) or 0.0) + 0.05 < float(before.get("readability", 0.0) or 0.0):
        return True
    if float(after.get("ai_trace_score", 0.0) or 0.0) > float(before.get("ai_trace_score", 0.0) or 0.0) + 0.05:
        return True
    return len(after.get("issues", [])) > len(before.get("issues", []))


__all__ = ["apply_return_loop_revision_v1", "run_return_loop_revision_loop_v1"]
