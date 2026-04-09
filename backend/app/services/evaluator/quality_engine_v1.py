from __future__ import annotations

import re
from typing import Any, Dict, List, Mapping, Optional

from app.services.evaluator.scene_evaluator_v1 import SceneEvaluatorV1


_HOOK_THRESHOLD = 0.58
_COHERENCE_THRESHOLD = 0.58
_READABILITY_THRESHOLD = 0.60
_AI_TRACE_THRESHOLD = 0.34

_AI_TRACE_PATTERNS = (
    ("there was a sense that", 0.18),
    ("there was a sense of", 0.18),
    ("it seemed that", 0.18),
    ("couldn't help but", 0.16),
    ("in that moment", 0.15),
    ("suddenly", 0.10),
    ("began to", 0.08),
    ("started to", 0.08),
    ("was able to", 0.06),
)

_ISSUE_ORDER = (
    "weak_hook",
    "readability_drag",
    "ai_trace_phrasing",
    "coherence_gap",
)


def evaluate_text_quality(text: str, context: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    source_text = (text or "").strip()
    normalized_context = _normalize_context(context)

    evaluator = SceneEvaluatorV1()
    scene_result = evaluator.evaluate(
        {
            "text": source_text,
            "ce_summary": normalized_context["ce_summary"],
            "ce_signals": normalized_context["ce_signals"],
            "pattern_features": normalized_context["pattern_features"],
            "beats": normalized_context["beats"],
            "emotional_valence": normalized_context["emotional_valence"],
            "metadata": normalized_context["metadata"],
            "scene_type": normalized_context["scene_type"],
        }
    )
    metrics = _analyze_text(source_text)

    coherence_score = _round01(scene_result.scene_scores["clarity_coherence"].score / 10.0)
    hook_strength = _round01(scene_result.scene_scores["hook_strength"].score / 10.0)
    readability = _round01(
        (scene_result.scene_scores["pacing_tightness"].score / 10.0) * 0.6 + coherence_score * 0.4
    )
    ai_trace_score = _compute_ai_trace_score(source_text, metrics)
    issues = _collect_issues(
        coherence_score=coherence_score,
        hook_strength=hook_strength,
        readability=readability,
        ai_trace_score=ai_trace_score,
        metrics=metrics,
    )

    return {
        "coherence_score": coherence_score,
        "hook_strength": hook_strength,
        "ai_trace_score": ai_trace_score,
        "readability": readability,
        "issues": issues,
        "scene_mode": scene_result.mode,
        "warnings": list(scene_result.warnings),
        "scene_evaluator_context": evaluator.to_evaluator_context(scene_result),
        "metrics": {
            "word_count": metrics["word_count"],
            "sentence_count": metrics["sentence_count"],
            "avg_sentence_length": round(metrics["avg_sentence_length"], 4),
            "long_sentence_count": metrics["long_sentence_count"],
            "lexical_diversity": round(metrics["lexical_diversity"], 4),
        },
    }


def _normalize_context(context: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    if not isinstance(context, Mapping):
        return {
            "ce_summary": None,
            "ce_signals": [],
            "pattern_features": [],
            "beats": [],
            "emotional_valence": {},
            "metadata": {},
            "scene_type": None,
        }

    return {
        "ce_summary": context.get("ce_summary"),
        "ce_signals": _coerce_list(context.get("ce_signals")),
        "pattern_features": _coerce_list(context.get("pattern_features")),
        "beats": _coerce_list(context.get("beats")),
        "emotional_valence": _coerce_dict(context.get("emotional_valence")),
        "metadata": _coerce_dict(context.get("metadata")),
        "scene_type": context.get("scene_type"),
    }


def _coerce_list(value: Any) -> List[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return list(value)
    if isinstance(value, tuple):
        return list(value)
    return [value]


def _coerce_dict(value: Any) -> Dict[str, Any]:
    if isinstance(value, dict):
        return dict(value)
    return {}


def _analyze_text(text: str) -> Dict[str, Any]:
    clean = text or ""
    words = re.findall(r"[A-Za-z0-9']+|[\u4e00-\u9fff]+", clean.lower())
    sentences = [segment.strip() for segment in re.split(r"[.!?！？。;；]+", clean) if segment.strip()]
    word_count = len(words)
    sentence_count = max(1, len(sentences))
    avg_sentence_length = word_count / sentence_count if sentence_count else float(word_count)
    long_sentence_count = sum(1 for sentence in sentences if len(sentence.split()) > 24)
    lexical_diversity = (len(set(words)) / word_count) if word_count else 0.0
    return {
        "word_count": word_count,
        "sentence_count": sentence_count,
        "avg_sentence_length": avg_sentence_length,
        "long_sentence_count": long_sentence_count,
        "lexical_diversity": lexical_diversity,
    }


def _compute_ai_trace_score(text: str, metrics: Mapping[str, Any]) -> float:
    lowered = (text or "").lower()
    score = 0.0
    for phrase, weight in _AI_TRACE_PATTERNS:
        count = lowered.count(phrase)
        if count:
            score += weight * count

    long_sentence_count = int(metrics.get("long_sentence_count", 0) or 0)
    avg_sentence_length = float(metrics.get("avg_sentence_length", 0.0) or 0.0)
    lexical_diversity = float(metrics.get("lexical_diversity", 0.0) or 0.0)

    if long_sentence_count:
        score += min(0.18, long_sentence_count * 0.06)
    if avg_sentence_length > 24.0:
        score += 0.08
    if lexical_diversity < 0.32:
        score += 0.08

    return _round01(score)


def _collect_issues(
    *,
    coherence_score: float,
    hook_strength: float,
    readability: float,
    ai_trace_score: float,
    metrics: Mapping[str, Any],
) -> List[Dict[str, Any]]:
    issues: Dict[str, Dict[str, Any]] = {}

    if hook_strength < _HOOK_THRESHOLD:
        issues["weak_hook"] = {
            "code": "weak_hook",
            "severity": "medium",
            "reason": "hook_strength_below_threshold",
            "metric": hook_strength,
        }

    if readability < _READABILITY_THRESHOLD or int(metrics.get("long_sentence_count", 0) or 0) > 0:
        issues["readability_drag"] = {
            "code": "readability_drag",
            "severity": "medium",
            "reason": "readability_below_threshold_or_long_sentences_present",
            "metric": readability,
        }

    if ai_trace_score > _AI_TRACE_THRESHOLD:
        issues["ai_trace_phrasing"] = {
            "code": "ai_trace_phrasing",
            "severity": "medium",
            "reason": "ai_trace_score_above_threshold",
            "metric": ai_trace_score,
        }

    if coherence_score < _COHERENCE_THRESHOLD:
        issues["coherence_gap"] = {
            "code": "coherence_gap",
            "severity": "low",
            "reason": "coherence_score_below_threshold",
            "metric": coherence_score,
        }

    return [issues[code] for code in _ISSUE_ORDER if code in issues]


def _round01(value: float) -> float:
    return round(max(0.0, min(1.0, value)), 4)


__all__ = ["evaluate_text_quality"]
