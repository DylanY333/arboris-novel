from __future__ import annotations

import re
from typing import Any, Dict, List, Mapping, Optional

from app.services.evaluator.monetization_engine_v1 import evaluate_commercial_pull_v1
from app.services.evaluator.quality_engine_v1 import evaluate_text_quality


_CLIFFHANGER_THRESHOLD = 0.58
_UNRESOLVED_PRESSURE_THRESHOLD = 0.56
_NEXT_CHAPTER_DRIVE_THRESHOLD = 0.56
_SIGNAL_DENSITY_THRESHOLD = 0.54

_CLIFFHANGER_PATTERNS = (
    ("?", 0.22),
    ("before dawn", 0.18),
    ("before morning", 0.18),
    ("before sunrise", 0.18),
    ("what waited next", 0.18),
    ("still no safe choice", 0.18),
    ("would decide", 0.16),
)

_UNRESOLVED_PATTERNS = (
    ("still", 0.10),
    ("not yet", 0.16),
    ("before", 0.12),
    ("until", 0.12),
    ("owed", 0.12),
    ("debt", 0.12),
    ("if ", 0.10),
    ("would", 0.08),
    ("had to", 0.12),
)

_NEXT_CHAPTER_PATTERNS = (
    ("next", 0.12),
    ("before dawn", 0.14),
    ("before morning", 0.14),
    ("before sunrise", 0.14),
    ("tomorrow", 0.10),
    ("by sunrise", 0.12),
    ("had to", 0.12),
    ("would have to", 0.14),
    ("still had", 0.12),
    ("the next move", 0.14),
)

_ISSUE_ORDER = (
    "weak_cliffhanger_strength",
    "low_unresolved_pressure_continuity",
    "low_next_chapter_drive",
    "sparse_return_loop_signal_density",
    "over_twist_risk",
)


def evaluate_return_loop_signal_v1(text: str, context: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    source_text = (text or "").strip()
    quality = evaluate_text_quality(source_text, context)
    commercial = evaluate_commercial_pull_v1(source_text, context)
    metrics = _analyze_text(source_text)

    cliffhanger_strength = _score_cliffhanger(source_text, metrics)
    unresolved_pressure_continuity = _score_patterns(source_text, _UNRESOLVED_PATTERNS)
    next_chapter_drive = _score_patterns(source_text, _NEXT_CHAPTER_PATTERNS)
    return_loop_signal_density = _score_density(metrics)

    issues = _collect_issues(
        text=source_text,
        cliffhanger_strength=cliffhanger_strength,
        unresolved_pressure_continuity=unresolved_pressure_continuity,
        next_chapter_drive=next_chapter_drive,
        return_loop_signal_density=return_loop_signal_density,
        metrics=metrics,
    )

    return {
        "cliffhanger_strength": cliffhanger_strength,
        "unresolved_pressure_continuity": unresolved_pressure_continuity,
        "next_chapter_drive": next_chapter_drive,
        "return_loop_signal_density": return_loop_signal_density,
        "issues": issues,
        "return_loop_summary": (
            f"cliffhanger={cliffhanger_strength:.4f}; "
            f"pressure={unresolved_pressure_continuity:.4f}; "
            f"drive={next_chapter_drive:.4f}; "
            f"density={return_loop_signal_density:.4f}; "
            f"issues={','.join(issue['code'] for issue in issues) or 'none'}"
        ),
        "quality_guard": {
            "hook_strength": quality["hook_strength"],
            "coherence_score": quality["coherence_score"],
            "readability": quality["readability"],
            "ai_trace_score": quality["ai_trace_score"],
        },
        "commercial_guard": {
            "pay_hook_score": commercial["pay_hook_score"],
            "cliffhanger_score": commercial["cliffhanger_score"],
            "reader_drive_score": commercial["reader_drive_score"],
            "emotional_pull_score": commercial["emotional_pull_score"],
        },
        "metrics": metrics,
    }


def _analyze_text(text: str) -> Dict[str, Any]:
    sentences = [segment.strip() for segment in re.split(r"[.!?！？。]+", text or "") if segment.strip()]
    last_two = " ".join(sentences[-2:]).lower() if sentences else ""
    ending = sentences[-1].lower() if sentences else ""
    signal_count = sum(
        last_two.count(token)
        for token in (
            "before",
            "until",
            "next",
            "still",
            "would",
            "had to",
            "what waited",
            "debt",
        )
    )
    return {
        "sentence_count": len(sentences),
        "ending_sentence": ending,
        "last_two_sentences": last_two,
        "ends_with_question": (text or "").rstrip().endswith("?"),
        "ending_has_deadline_pressure": any(token in ending for token in ("before", "until", "dawn", "morning", "sunrise")),
        "signal_count": signal_count,
        "question_count": (text or "").count("?"),
    }


def _score_patterns(text: str, patterns: tuple[tuple[str, float], ...]) -> float:
    lowered = (text or "").lower()
    score = 0.0
    for phrase, weight in patterns:
        count = lowered.count(phrase)
        if count:
            score += min(weight * count, weight * 1.5)
    return _round01(score)


def _score_cliffhanger(text: str, metrics: Mapping[str, Any]) -> float:
    lowered = (text or "").lower()
    score = _score_patterns(lowered, _CLIFFHANGER_PATTERNS)
    if bool(metrics.get("ends_with_question")):
        score += 0.12
    if bool(metrics.get("ending_has_deadline_pressure")):
        score += 0.10
    if "would decide" in lowered or "what waited next" in lowered:
        score += 0.08
    return _round01(score)


def _score_density(metrics: Mapping[str, Any]) -> float:
    signal_count = int(metrics.get("signal_count", 0) or 0)
    sentence_count = max(1, int(metrics.get("sentence_count", 0) or 0))
    density = min(1.0, signal_count / float(sentence_count * 2))
    if bool(metrics.get("ending_has_deadline_pressure")):
        density += 0.10
    if bool(metrics.get("ends_with_question")):
        density += 0.08
    return _round01(density)


def _collect_issues(
    *,
    text: str,
    cliffhanger_strength: float,
    unresolved_pressure_continuity: float,
    next_chapter_drive: float,
    return_loop_signal_density: float,
    metrics: Mapping[str, Any],
) -> List[Dict[str, Any]]:
    issues: Dict[str, Dict[str, Any]] = {}

    if cliffhanger_strength < _CLIFFHANGER_THRESHOLD:
        issues["weak_cliffhanger_strength"] = {
            "code": "weak_cliffhanger_strength",
            "severity": "medium",
            "reason": "cliffhanger_strength_below_threshold",
            "metric": cliffhanger_strength,
        }

    if unresolved_pressure_continuity < _UNRESOLVED_PRESSURE_THRESHOLD:
        issues["low_unresolved_pressure_continuity"] = {
            "code": "low_unresolved_pressure_continuity",
            "severity": "medium",
            "reason": "unresolved_pressure_continuity_below_threshold",
            "metric": unresolved_pressure_continuity,
        }

    if next_chapter_drive < _NEXT_CHAPTER_DRIVE_THRESHOLD:
        issues["low_next_chapter_drive"] = {
            "code": "low_next_chapter_drive",
            "severity": "medium",
            "reason": "next_chapter_drive_below_threshold",
            "metric": next_chapter_drive,
        }

    if return_loop_signal_density < _SIGNAL_DENSITY_THRESHOLD:
        issues["sparse_return_loop_signal_density"] = {
            "code": "sparse_return_loop_signal_density",
            "severity": "low",
            "reason": "return_loop_signal_density_below_threshold",
            "metric": return_loop_signal_density,
        }

    if int(metrics.get("question_count", 0) or 0) > 1 or text.count("!") > 1:
        issues["over_twist_risk"] = {
            "code": "over_twist_risk",
            "severity": "low",
            "reason": "excess_punctuation_or_overloaded_hooking",
            "metric": 1.0,
        }

    return [issues[code] for code in _ISSUE_ORDER if code in issues]


def _round01(value: float) -> float:
    return round(max(0.0, min(1.0, value)), 4)


__all__ = ["evaluate_return_loop_signal_v1"]
