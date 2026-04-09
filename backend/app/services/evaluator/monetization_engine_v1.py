from __future__ import annotations

import re
from typing import Any, Dict, List, Mapping, Optional

from app.services.evaluator.quality_engine_v1 import evaluate_text_quality


_PAY_HOOK_THRESHOLD = 0.56
_CLIFFHANGER_THRESHOLD = 0.54
_READER_DRIVE_THRESHOLD = 0.56
_EMOTIONAL_PULL_THRESHOLD = 0.52

_PAY_HOOK_PATTERNS = (
    ("price", 0.20),
    ("cost", 0.18),
    ("debt", 0.18),
    ("owed", 0.14),
    ("lose", 0.12),
    ("before dawn", 0.18),
    ("before morning", 0.18),
    ("if she failed", 0.20),
    ("if he failed", 0.20),
    ("if they failed", 0.20),
)

_CLIFFHANGER_PATTERNS = (
    ("?", 0.24),
    ("before the door", 0.18),
    ("before dawn", 0.16),
    ("before morning", 0.16),
    ("the next move", 0.18),
    ("what waited", 0.18),
    ("or everything", 0.16),
)

_DRIVE_PATTERNS = (
    ("had to", 0.12),
    ("must", 0.12),
    ("before", 0.12),
    ("now", 0.08),
    ("next", 0.08),
    ("decide", 0.12),
    ("run", 0.08),
    ("open", 0.06),
)

_EMOTIONAL_PATTERNS = (
    ("fear", 0.16),
    ("hunger", 0.16),
    ("shame", 0.16),
    ("love", 0.14),
    ("rage", 0.14),
    ("grief", 0.14),
    ("panic", 0.14),
    ("hope", 0.10),
    ("desperate", 0.12),
)

_ISSUE_ORDER = (
    "weak_pay_hook",
    "weak_cliffhanger",
    "low_reader_drive",
    "low_emotional_pull",
    "over_resolved_closure",
)


def evaluate_commercial_pull_v1(text: str, context: Optional[Mapping[str, Any]] = None) -> Dict[str, Any]:
    source_text = (text or "").strip()
    quality = evaluate_text_quality(source_text, context)
    metrics = _analyze_text(source_text)

    pay_hook_score = _score_patterns(source_text, _PAY_HOOK_PATTERNS)
    cliffhanger_score = _score_cliffhanger(source_text)
    reader_drive_score = _score_patterns(source_text, _DRIVE_PATTERNS)
    emotional_pull_score = _score_patterns(source_text, _EMOTIONAL_PATTERNS)

    issues = _collect_issues(
        text=source_text,
        pay_hook_score=pay_hook_score,
        cliffhanger_score=cliffhanger_score,
        reader_drive_score=reader_drive_score,
        emotional_pull_score=emotional_pull_score,
        quality=quality,
    )

    return {
        "pay_hook_score": pay_hook_score,
        "cliffhanger_score": cliffhanger_score,
        "reader_drive_score": reader_drive_score,
        "emotional_pull_score": emotional_pull_score,
        "commercial_risk_flags": [issue["code"] for issue in issues],
        "commercial_summary": _build_summary(
            pay_hook_score=pay_hook_score,
            cliffhanger_score=cliffhanger_score,
            reader_drive_score=reader_drive_score,
            emotional_pull_score=emotional_pull_score,
            issue_codes=[issue["code"] for issue in issues],
        ),
        "issues": issues,
        "quality_guard": {
            "hook_strength": quality["hook_strength"],
            "coherence_score": quality["coherence_score"],
            "readability": quality["readability"],
            "ai_trace_score": quality["ai_trace_score"],
        },
        "metrics": metrics,
    }


def _analyze_text(text: str) -> Dict[str, Any]:
    sentences = [segment.strip() for segment in re.split(r"[.!?！？。]+", text or "") if segment.strip()]
    ending = sentences[-1].lower() if sentences else ""
    return {
        "sentence_count": len(sentences),
        "ending_sentence": ending,
        "ends_with_question": (text or "").rstrip().endswith("?"),
        "ending_has_choice_pressure": any(token in ending for token in ("before", "decide", "price", "cost", "waited")),
    }


def _score_patterns(text: str, patterns: tuple[tuple[str, float], ...]) -> float:
    lowered = (text or "").lower()
    score = 0.0
    for phrase, weight in patterns:
        count = lowered.count(phrase)
        if count:
            score += min(weight * count, weight * 1.5)
    return _round01(score)


def _score_cliffhanger(text: str) -> float:
    lowered = (text or "").lower()
    base = _score_patterns(lowered, _CLIFFHANGER_PATTERNS)
    if lowered.rstrip().endswith("?"):
        base += 0.12
    if re.search(r"\b(before|until|or everything)\b", lowered):
        base += 0.10
    return _round01(base)


def _collect_issues(
    *,
    text: str,
    pay_hook_score: float,
    cliffhanger_score: float,
    reader_drive_score: float,
    emotional_pull_score: float,
    quality: Mapping[str, Any],
) -> List[Dict[str, Any]]:
    issues: Dict[str, Dict[str, Any]] = {}

    if pay_hook_score < _PAY_HOOK_THRESHOLD:
        issues["weak_pay_hook"] = {
            "code": "weak_pay_hook",
            "severity": "medium",
            "reason": "pay_hook_score_below_threshold",
            "metric": pay_hook_score,
        }

    if cliffhanger_score < _CLIFFHANGER_THRESHOLD:
        issues["weak_cliffhanger"] = {
            "code": "weak_cliffhanger",
            "severity": "medium",
            "reason": "cliffhanger_score_below_threshold",
            "metric": cliffhanger_score,
        }

    if reader_drive_score < _READER_DRIVE_THRESHOLD:
        issues["low_reader_drive"] = {
            "code": "low_reader_drive",
            "severity": "medium",
            "reason": "reader_drive_score_below_threshold",
            "metric": reader_drive_score,
        }

    if emotional_pull_score < _EMOTIONAL_PULL_THRESHOLD:
        issues["low_emotional_pull"] = {
            "code": "low_emotional_pull",
            "severity": "low",
            "reason": "emotional_pull_score_below_threshold",
            "metric": emotional_pull_score,
        }

    if _looks_over_resolved(text) and not issues.get("weak_cliffhanger"):
        issues["over_resolved_closure"] = {
            "code": "over_resolved_closure",
            "severity": "low",
            "reason": "ending_sentence_closes_without_forward_pressure",
            "metric": 1.0,
        }

    if float(quality.get("ai_trace_score", 0.0) or 0.0) > 0.40:
        issues.pop("low_emotional_pull", None)

    return [issues[code] for code in _ISSUE_ORDER if code in issues]


def _looks_over_resolved(text: str) -> bool:
    ending = (text or "").strip().lower()
    if ending.endswith("?"):
        return False
    resolved_markers = ("was over.", "ended there.", "they were safe.", "everything was fine.", "nothing else moved.")
    return any(marker in ending for marker in resolved_markers)


def _build_summary(
    *,
    pay_hook_score: float,
    cliffhanger_score: float,
    reader_drive_score: float,
    emotional_pull_score: float,
    issue_codes: List[str],
) -> str:
    return (
        f"pay_hook={pay_hook_score:.4f}; cliffhanger={cliffhanger_score:.4f}; "
        f"reader_drive={reader_drive_score:.4f}; emotional_pull={emotional_pull_score:.4f}; "
        f"issues={','.join(issue_codes) or 'none'}"
    )


def _round01(value: float) -> float:
    return round(max(0.0, min(1.0, value)), 4)


__all__ = ["evaluate_commercial_pull_v1"]
