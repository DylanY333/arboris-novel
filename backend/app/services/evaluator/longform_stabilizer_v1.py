from __future__ import annotations

import re
from statistics import mean
from typing import Any, Dict, List, Mapping, Optional, Sequence

from app.services.evaluator.monetization_engine_v1 import evaluate_commercial_pull_v1
from app.services.evaluator.quality_engine_v1 import evaluate_text_quality
from app.services.evaluator.return_loop_engine_v1 import evaluate_return_loop_signal_v1


_WORLD_THRESHOLD = 0.58
_ARC_THRESHOLD = 0.62
_PACING_THRESHOLD = 0.58
_COLLAPSE_THRESHOLD = 0.60

_ISSUE_ORDER = (
    "low_world_consistency_across_windows",
    "low_character_arc_consistency",
    "unstable_pacing",
    "collapse_risk",
)

_STOPWORDS = {
    "the",
    "and",
    "with",
    "that",
    "from",
    "this",
    "into",
    "over",
    "under",
    "when",
    "while",
    "after",
    "before",
    "their",
    "there",
    "were",
    "they",
    "them",
    "then",
    "just",
    "still",
    "have",
    "had",
}


def evaluate_longform_stability_v1(
    chapter_window: Sequence[str] | str,
    context: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    chapters = _normalize_window(chapter_window)
    if not chapters:
        return {
            "world_consistency_across_windows": 0.0,
            "character_arc_consistency": 0.0,
            "pacing_stability": 0.0,
            "anti_collapse_stabilization": 0.0,
            "issues": [{"code": "collapse_risk", "severity": "high", "reason": "empty_window", "metric": 0.0}],
            "longform_summary": "world=0.0000; arc=0.0000; pacing=0.0000; collapse=0.0000; issues=collapse_risk",
            "chapter_metrics": [],
            "window_policy": "bounded_multi_chapter_slice_only",
        }

    chapter_metrics = [_chapter_metrics(chapter, context) for chapter in chapters]
    world_consistency = _score_world_consistency(chapters, context)
    character_arc_consistency = _score_character_arc(chapters, context)
    pacing_stability = _score_pacing(chapter_metrics)
    anti_collapse_stabilization = _score_anti_collapse(chapter_metrics)
    issues = _collect_issues(
        world_consistency=world_consistency,
        character_arc_consistency=character_arc_consistency,
        pacing_stability=pacing_stability,
        anti_collapse_stabilization=anti_collapse_stabilization,
    )

    return {
        "world_consistency_across_windows": world_consistency,
        "character_arc_consistency": character_arc_consistency,
        "pacing_stability": pacing_stability,
        "anti_collapse_stabilization": anti_collapse_stabilization,
        "issues": issues,
        "longform_summary": (
            f"world={world_consistency:.4f}; "
            f"arc={character_arc_consistency:.4f}; "
            f"pacing={pacing_stability:.4f}; "
            f"collapse={anti_collapse_stabilization:.4f}; "
            f"issues={','.join(issue['code'] for issue in issues) or 'none'}"
        ),
        "chapter_metrics": chapter_metrics,
        "window_policy": "bounded_multi_chapter_slice_only",
    }


def _normalize_window(chapter_window: Sequence[str] | str) -> List[str]:
    if isinstance(chapter_window, str):
        stripped = chapter_window.strip()
        return [stripped] if stripped else []
    chapters = []
    for chapter in chapter_window:
        text = str(chapter or "").strip()
        if text:
            chapters.append(text)
    return chapters


def _chapter_metrics(text: str, context: Optional[Mapping[str, Any]]) -> Dict[str, Any]:
    quality = evaluate_text_quality(text, context)
    commercial = evaluate_commercial_pull_v1(text, context)
    return_loop = evaluate_return_loop_signal_v1(text, context)
    sentences = [segment.strip() for segment in re.split(r"[.!?！？。]+", text or "") if segment.strip()]
    return {
        "text": text,
        "sentence_count": len(sentences),
        "quality_guard": {
            "hook_strength": quality["hook_strength"],
            "coherence_score": quality["coherence_score"],
            "readability": quality["readability"],
            "ai_trace_score": quality["ai_trace_score"],
        },
        "commercial_guard": {
            "reader_drive_score": commercial["reader_drive_score"],
            "cliffhanger_score": commercial["cliffhanger_score"],
        },
        "return_loop_guard": {
            "next_chapter_drive": return_loop["next_chapter_drive"],
            "return_loop_signal_density": return_loop["return_loop_signal_density"],
        },
    }


def _score_world_consistency(chapters: Sequence[str], context: Optional[Mapping[str, Any]]) -> float:
    anchor_terms = [str(term).lower() for term in (context or {}).get("setting_terms", []) if str(term).strip()]
    primary_character = str((context or {}).get("primary_character", "")).strip().lower()
    chapter_terms = [_dominant_terms(chapter) for chapter in chapters]
    pair_scores: List[float] = []
    for left, right in zip(chapter_terms, chapter_terms[1:]):
        if not left or not right:
            pair_scores.append(0.0)
            continue
        overlap = len(left & right) / float(max(len(left), len(right)))
        pair_scores.append(overlap)
    base_overlap = mean(pair_scores) if pair_scores else 0.0
    anchor_coverage = 0.0
    if anchor_terms:
        limited_anchor_terms = anchor_terms[:2]
        anchor_coverage = mean(
            sum(1 for term in limited_anchor_terms if term in chapter.lower()) / float(len(limited_anchor_terms))
            for chapter in chapters
        )
    primary_coverage = 0.0
    if primary_character:
        primary_coverage = sum(1 for chapter in chapters if primary_character in chapter.lower()) / float(len(chapters))
    recurring_terms = _recurring_term_ratio(chapter_terms)
    return _round01(
        (base_overlap * 0.25)
        + (anchor_coverage * 0.45)
        + (primary_coverage * 0.20)
        + (recurring_terms * 0.10)
    )


def _score_character_arc(chapters: Sequence[str], context: Optional[Mapping[str, Any]]) -> float:
    primary = str((context or {}).get("primary_character", "")).strip()
    if not primary:
        primary = _first_capitalized_token(chapters[0]) if chapters else ""
    if not primary:
        return 0.55
    presence_ratio = sum(1 for chapter in chapters if primary.lower() in chapter.lower()) / float(len(chapters))
    verbs = ("decided", "kept", "refused", "promised", "owed", "chose", "could not", "still had")
    progression_ratio = sum(1 for chapter in chapters if any(verb in chapter.lower() for verb in verbs)) / float(len(chapters))
    return _round01((presence_ratio * 0.6) + (progression_ratio * 0.4))


def _score_pacing(chapter_metrics: Sequence[Mapping[str, Any]]) -> float:
    sentence_counts = [int(metric.get("sentence_count", 0) or 0) for metric in chapter_metrics]
    if not sentence_counts:
        return 0.0
    avg_count = mean(sentence_counts)
    variance = mean(abs(count - avg_count) for count in sentence_counts)
    pacing_balance = 1.0 - min(variance / max(avg_count, 1.0), 1.0)
    drive_floor = min(
        float(metric["commercial_guard"]["reader_drive_score"]) + float(metric["return_loop_guard"]["next_chapter_drive"])
        for metric in chapter_metrics
    ) / 2.0
    return _round01((pacing_balance * 0.6) + (drive_floor * 0.4))


def _score_anti_collapse(chapter_metrics: Sequence[Mapping[str, Any]]) -> float:
    if not chapter_metrics:
        return 0.0
    quality_floor = min(
        (
            float(metric["quality_guard"]["hook_strength"])
            + float(metric["quality_guard"]["coherence_score"])
            + float(metric["quality_guard"]["readability"])
            + (1.0 - float(metric["quality_guard"]["ai_trace_score"]))
        )
        / 4.0
        for metric in chapter_metrics
    )
    drive_floor = min(
        (
            float(metric["commercial_guard"]["reader_drive_score"])
            + float(metric["commercial_guard"]["cliffhanger_score"])
            + float(metric["return_loop_guard"]["next_chapter_drive"])
        )
        / 3.0
        for metric in chapter_metrics
    )
    return _round01((quality_floor * 0.55) + (drive_floor * 0.45))


def _dominant_terms(text: str) -> set[str]:
    words = re.findall(r"[a-zA-Z]{4,}", text.lower())
    return {word for word in words if word not in _STOPWORDS}


def _recurring_term_ratio(chapter_terms: Sequence[set[str]]) -> float:
    if not chapter_terms:
        return 0.0
    combined: set[str] = set().union(*chapter_terms)
    if not combined:
        return 0.0
    recurring = {
        term
        for term in combined
        if sum(1 for terms in chapter_terms if term in terms) >= 2
    }
    return len(recurring) / float(len(combined))


def _first_capitalized_token(text: str) -> str:
    match = re.search(r"\b([A-Z][a-z]{2,})\b", text or "")
    return match.group(1) if match else ""


def _collect_issues(
    *,
    world_consistency: float,
    character_arc_consistency: float,
    pacing_stability: float,
    anti_collapse_stabilization: float,
) -> List[Dict[str, Any]]:
    issues: Dict[str, Dict[str, Any]] = {}
    if world_consistency < _WORLD_THRESHOLD:
        issues["low_world_consistency_across_windows"] = {
            "code": "low_world_consistency_across_windows",
            "severity": "medium",
            "reason": "world_consistency_below_threshold",
            "metric": world_consistency,
        }
    if character_arc_consistency < _ARC_THRESHOLD:
        issues["low_character_arc_consistency"] = {
            "code": "low_character_arc_consistency",
            "severity": "medium",
            "reason": "character_arc_consistency_below_threshold",
            "metric": character_arc_consistency,
        }
    if pacing_stability < _PACING_THRESHOLD:
        issues["unstable_pacing"] = {
            "code": "unstable_pacing",
            "severity": "medium",
            "reason": "pacing_stability_below_threshold",
            "metric": pacing_stability,
        }
    if anti_collapse_stabilization < _COLLAPSE_THRESHOLD:
        issues["collapse_risk"] = {
            "code": "collapse_risk",
            "severity": "high",
            "reason": "anti_collapse_stabilization_below_threshold",
            "metric": anti_collapse_stabilization,
        }
    return [issues[code] for code in _ISSUE_ORDER if code in issues]


def _round01(value: float) -> float:
    return round(max(0.0, min(1.0, value)), 4)


__all__ = ["evaluate_longform_stability_v1"]
