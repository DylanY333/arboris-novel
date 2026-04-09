from __future__ import annotations

import re
from typing import Any, Dict, List, Mapping, Optional, Sequence

from app.services.evaluator.quality_engine_v1 import evaluate_text_quality


_HOOK_KEYWORDS = ("alarm", "danger", "mystery", "secret", "shadow", "storm", "threat", "whisper")
_AI_TRACE_REPLACEMENTS = (
    (r"\bthere was a sense that\b", ""),
    (r"\bthere was a sense of\b", ""),
    (r"\bit seemed that\b", ""),
    (r"\bcouldn't help but\b", ""),
    (r"\bin that moment\b", "then"),
    (r"\bsuddenly\b", ""),
    (r"\bbegan to\b", ""),
    (r"\bstarted to\b", ""),
    (r"\bwas able to\b", "could"),
)
_FLOW_SPLITS = (
    (r",\s+but\s+", ". But "),
    (r",\s+and\s+", ". "),
    (r"\s+because\s+", ". Because "),
    (r";\s*", ". "),
)


def apply_revision(text: str, evaluation: Mapping[str, Any]) -> Dict[str, Any]:
    original = (text or "").strip()
    issue_codes = _issue_codes(evaluation.get("issues"))
    if not original or not issue_codes:
        return {
            "revised_text": original,
            "applied_strategies": [],
            "issue_strategy_map": {},
            "delta_summary": "changed=false; strategies=none; chars_delta=0",
            "changed": False,
        }

    if _should_skip_style_only_revision(evaluation, issue_codes):
        return {
            "revised_text": original,
            "applied_strategies": [],
            "issue_strategy_map": {code: [] for code in issue_codes},
            "delta_summary": "changed=false; strategies=none; chars_delta=0",
            "changed": False,
        }

    revised = original
    strategies: List[str] = []
    issue_strategy_map: Dict[str, List[str]] = {code: [] for code in issue_codes}

    if "ai_trace_phrasing" in issue_codes:
        revised, changed = _trim_ai_trace_phrases(revised)
        if changed:
            _append_strategy(
                strategies,
                issue_strategy_map,
                "trim_ai_trace_phrases",
                ("ai_trace_phrasing",),
            )

    if "readability_drag" in issue_codes or "coherence_gap" in issue_codes:
        revised, changed = _tighten_sentence_flow(revised)
        if changed:
            _append_strategy(
                strategies,
                issue_strategy_map,
                "tighten_sentence_flow",
                tuple(code for code in ("readability_drag", "coherence_gap") if code in issue_codes),
            )

    if "weak_hook" in issue_codes:
        revised, changed = _reinforce_opening_hook(revised)
        if changed:
            _append_strategy(
                strategies,
                issue_strategy_map,
                "tighten_opening_hook",
                ("weak_hook",),
            )

    revised = _normalize_spacing(revised)
    changed = revised != original
    return {
        "revised_text": revised,
        "applied_strategies": strategies,
        "issue_strategy_map": {code: issue_strategy_map[code] for code in issue_codes},
        "delta_summary": (
            f"changed={str(changed).lower()}; strategies={','.join(strategies) or 'none'}; "
            f"chars_delta={len(revised) - len(original)}"
        ),
        "changed": changed,
    }


def run_quality_revision_loop(text: str, context: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    evaluation_before = evaluate_text_quality(text, context)
    revision = apply_revision(text, evaluation_before)
    evaluation_after = evaluate_text_quality(revision["revised_text"], context)
    return {
        "input_text": (text or "").strip(),
        "evaluation_before": evaluation_before,
        "revision": revision,
        "evaluation_after": evaluation_after,
        "improvement_detected": _is_improved(evaluation_before, evaluation_after),
        "regression_detected": _is_regression(evaluation_before, evaluation_after),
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


def _trim_ai_trace_phrases(text: str) -> tuple[str, bool]:
    updated = text
    changed = False
    for pattern, replacement in _AI_TRACE_REPLACEMENTS:
        next_text, count = re.subn(pattern, replacement, updated, flags=re.IGNORECASE)
        if count:
            updated = next_text
            changed = True
    return updated, changed


def _tighten_sentence_flow(text: str) -> tuple[str, bool]:
    updated = text
    changed = False
    for pattern, replacement in _FLOW_SPLITS:
        next_text, count = re.subn(pattern, replacement, updated, flags=re.IGNORECASE)
        if count:
            updated = next_text
            changed = True
    return updated, changed


def _reinforce_opening_hook(text: str) -> tuple[str, bool]:
    stripped = text.strip()
    if not stripped:
        return stripped, False
    first_sentence_match = re.match(r"([^.!?！？。]+[.!?！？。]?)", stripped)
    first_sentence = first_sentence_match.group(1) if first_sentence_match else stripped
    lowered = first_sentence.lower()
    if any(keyword in lowered for keyword in _HOOK_KEYWORDS):
        return stripped, False
    hook_sentence = "A whisper of danger cut through the calm."
    return f"{hook_sentence} {stripped}", True


def _normalize_spacing(text: str) -> str:
    updated = re.sub(r"\s+", " ", text or "").strip()
    updated = re.sub(r"\s+([,.;!?])", r"\1", updated)
    updated = re.sub(r"\.\s+", ". ", updated)
    return updated.strip()


def _should_skip_style_only_revision(evaluation: Mapping[str, Any], issue_codes: Sequence[str]) -> bool:
    style_only_codes = {"readability_drag", "coherence_gap"}
    if not issue_codes or set(issue_codes) - style_only_codes:
        return False

    metrics = evaluation.get("metrics")
    if not isinstance(metrics, Mapping):
        metrics = {}

    ai_trace_score = float(evaluation.get("ai_trace_score", 0.0) or 0.0)
    hook_strength = float(evaluation.get("hook_strength", 0.0) or 0.0)
    readability = float(evaluation.get("readability", 0.0) or 0.0)
    long_sentence_count = int(metrics.get("long_sentence_count", 0) or 0)

    return (
        ai_trace_score <= 0.05
        and hook_strength >= 0.60
        and readability >= 0.59
        and long_sentence_count == 0
    )


def _score_total(evaluation: Mapping[str, Any]) -> float:
    return (
        float(evaluation.get("coherence_score", 0.0) or 0.0)
        + float(evaluation.get("hook_strength", 0.0) or 0.0)
        + float(evaluation.get("readability", 0.0) or 0.0)
        + (1.0 - float(evaluation.get("ai_trace_score", 0.0) or 0.0))
    )


def _is_improved(before: Mapping[str, Any], after: Mapping[str, Any]) -> bool:
    if len(after.get("issues", [])) < len(before.get("issues", [])):
        return True
    return _score_total(after) > _score_total(before)


def _is_regression(before: Mapping[str, Any], after: Mapping[str, Any]) -> bool:
    if len(after.get("issues", [])) > len(before.get("issues", [])):
        return True
    return _score_total(after) + 0.01 < _score_total(before)


__all__ = ["apply_revision", "run_quality_revision_loop"]
