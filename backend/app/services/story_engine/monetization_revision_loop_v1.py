from __future__ import annotations

import re
from typing import Any, Dict, List, Mapping, Optional, Sequence

from app.services.evaluator.monetization_engine_v1 import evaluate_commercial_pull_v1
from app.services.evaluator.quality_engine_v1 import evaluate_text_quality


def apply_monetization_revision_v1(text: str, evaluation: Mapping[str, Any], context: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    original = (text or "").strip()
    issue_codes = _issue_codes(evaluation.get("issues"))
    if not original or not issue_codes:
        return _unchanged_payload(original, issue_codes)

    quality_before = evaluate_text_quality(original, context)
    if _should_skip_revision(issue_codes, quality_before, evaluation):
        return _unchanged_payload(original, issue_codes)

    sentences = _split_sentences(original)
    if not sentences:
        return _unchanged_payload(original, issue_codes)

    strategies: List[str] = []
    issue_strategy_map: Dict[str, List[str]] = {code: [] for code in issue_codes}

    first_sentence = sentences[0]
    last_sentence = sentences[-1]

    if "weak_pay_hook" in issue_codes:
        updated = _append_cost_clause(first_sentence)
        if updated != first_sentence:
            first_sentence = updated
            _append_strategy(strategies, issue_strategy_map, "append_cost_clause", ("weak_pay_hook",))

    if "low_emotional_pull" in issue_codes:
        updated = _append_emotional_pressure(first_sentence)
        if updated != first_sentence:
            first_sentence = updated
            _append_strategy(strategies, issue_strategy_map, "append_emotional_pressure", ("low_emotional_pull",))

    if "weak_cliffhanger" in issue_codes or "low_reader_drive" in issue_codes or "over_resolved_closure" in issue_codes:
        updated = _reshape_last_line(last_sentence)
        if updated != last_sentence:
            last_sentence = updated
            target_codes = tuple(code for code in ("weak_cliffhanger", "low_reader_drive", "over_resolved_closure") if code in issue_codes)
            _append_strategy(strategies, issue_strategy_map, "reshape_last_line_as_hook", target_codes)

    sentences[0] = first_sentence
    sentences[-1] = last_sentence
    revised = _join_sentences(sentences)

    quality_after = evaluate_text_quality(revised, context)
    if _quality_regression_detected(quality_before, quality_after):
        return {
            **_unchanged_payload(original, issue_codes),
            "quality_guard_reverted": True,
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
        "quality_guard_reverted": False,
    }


def run_monetization_revision_loop_v1(text: str, context: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    evaluation_before = evaluate_commercial_pull_v1(text, context)
    quality_before = evaluate_text_quality(text, context)
    revision = apply_monetization_revision_v1(text, evaluation_before, context)
    evaluation_after = evaluate_commercial_pull_v1(revision["revised_text"], context)
    quality_after = evaluate_text_quality(revision["revised_text"], context)
    return {
        "input_text": (text or "").strip(),
        "evaluation_before": evaluation_before,
        "revision": revision,
        "evaluation_after": evaluation_after,
        "quality_before": quality_before,
        "quality_after": quality_after,
        "commercial_improvement_detected": _commercial_improved(evaluation_before, evaluation_after),
        "commercial_regression_detected": _commercial_regression(evaluation_before, evaluation_after),
        "quality_regression_detected": _quality_regression_detected(quality_before, quality_after),
    }


def _unchanged_payload(text: str, issue_codes: Sequence[str]) -> Dict[str, Any]:
    return {
        "revised_text": text,
        "applied_strategies": [],
        "issue_strategy_map": {code: [] for code in issue_codes},
        "delta_summary": "changed=false; strategies=none; chars_delta=0",
        "changed": False,
        "quality_guard_reverted": False,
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


def _split_sentences(text: str) -> List[str]:
    parts = re.findall(r"[^.!?！？。]+[.!?！？。]?", text or "")
    return [part.strip() for part in parts if part.strip()]


def _join_sentences(parts: Sequence[str]) -> str:
    return " ".join(part.strip() for part in parts if part.strip()).strip()


def _append_cost_clause(sentence: str) -> str:
    lowered = sentence.lower()
    if any(token in lowered for token in ("price", "cost", "debt", "owed", "lose")):
        return sentence
    sentence = sentence.rstrip(".!?！？。")
    return f"{sentence}. The price was already rising."


def _append_emotional_pressure(sentence: str) -> str:
    lowered = sentence.lower()
    if any(token in lowered for token in ("fear", "panic", "hope", "shame", "rage", "grief", "desperate")):
        return sentence
    price_tail = ". The price was already rising."
    if sentence.endswith(price_tail):
        base = sentence[: -len(price_tail)]
        return f"{base}. Fear sharpened every word{price_tail}"
    sentence = sentence.rstrip(".!?！？。")
    return f"{sentence}. Fear sharpened every word."


def _reshape_last_line(sentence: str) -> str:
    lowered = sentence.lower()
    if "what waited next" in lowered or "who paid the price" in lowered:
        return sentence
    stripped = sentence.rstrip(".!?！？。")
    return f"{stripped}. What waited next would decide who paid the price."


def _should_skip_revision(
    issue_codes: Sequence[str],
    quality: Mapping[str, Any],
    commercial: Mapping[str, Any],
) -> bool:
    if not issue_codes:
        return True
    if len(issue_codes) == 1 and issue_codes[0] == "low_emotional_pull":
        return float(quality.get("hook_strength", 0.0) or 0.0) >= 0.70
    metrics = commercial.get("metrics") if isinstance(commercial, Mapping) else {}
    if (
        "weak_pay_hook" not in issue_codes
        and isinstance(metrics, Mapping)
        and bool(metrics.get("ending_has_choice_pressure"))
        and float(quality.get("hook_strength", 0.0) or 0.0) >= 0.60
        and float(quality.get("readability", 0.0) or 0.0) >= 0.64
        and float(commercial.get("pay_hook_score", 0.0) or 0.0) >= 0.56
    ):
        return True
    return (
        float(quality.get("hook_strength", 0.0) or 0.0) >= 0.70
        and float(quality.get("coherence_score", 0.0) or 0.0) >= 0.70
        and float(quality.get("readability", 0.0) or 0.0) >= 0.64
        and float(quality.get("ai_trace_score", 0.0) or 0.0) <= 0.12
        and float(commercial.get("cliffhanger_score", 0.0) or 0.0) >= 0.58
        and float(commercial.get("reader_drive_score", 0.0) or 0.0) >= 0.58
    )


def _commercial_total(evaluation: Mapping[str, Any]) -> float:
    return (
        float(evaluation.get("pay_hook_score", 0.0) or 0.0)
        + float(evaluation.get("cliffhanger_score", 0.0) or 0.0)
        + float(evaluation.get("reader_drive_score", 0.0) or 0.0)
        + float(evaluation.get("emotional_pull_score", 0.0) or 0.0)
    )


def _commercial_improved(before: Mapping[str, Any], after: Mapping[str, Any]) -> bool:
    if len(after.get("issues", [])) < len(before.get("issues", [])):
        return True
    return _commercial_total(after) > _commercial_total(before)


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


__all__ = ["apply_monetization_revision_v1", "run_monetization_revision_loop_v1"]
