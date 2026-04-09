from __future__ import annotations

import re
from typing import Any, Dict, List, Mapping, Optional, Sequence


_PACK_LIMIT = 3
_RELEVANCE_THRESHOLD = 0.62
_PRECISION_THRESHOLD = 0.60
_ISSUE_ORDER = (
    "low_relevance_precision",
    "missing_character_slice",
    "missing_setting_slice",
    "pack_overflow_risk",
)
_STOPWORDS = {
    "the",
    "and",
    "with",
    "from",
    "that",
    "into",
    "over",
    "under",
    "while",
    "after",
    "before",
    "they",
    "them",
    "their",
    "this",
    "there",
}
_TYPE_PRIORITY = {
    "character": 0,
    "relationship": 1,
    "location": 2,
    "world": 3,
    "faction": 4,
    "item": 5,
    "concept": 6,
}


def rank_worldbook_candidates_v1(
    scene_text: str,
    candidates: Sequence[Mapping[str, Any]],
    context: Optional[Mapping[str, Any]] = None,
) -> List[Dict[str, Any]]:
    query_terms = _query_terms(scene_text, context)
    ranked: List[Dict[str, Any]] = []
    for raw in candidates:
        normalized = _normalize_candidate(raw)
        score = _candidate_score(normalized, query_terms, context)
        ranked.append(
            {
                "id": normalized["id"],
                "entity_type": normalized["entity_type"],
                "name": normalized["name"],
                "summary": normalized["summary"],
                "tags": normalized["tags"],
                "score": score,
                "matched_terms": [term for term in query_terms if term and term in normalized["search_blob"]],
            }
        )
    ranked.sort(
        key=lambda item: (
            -float(item["score"]),
            _TYPE_PRIORITY.get(str(item["entity_type"]), 99),
            str(item["id"]),
        )
    )
    return ranked


def build_worldbook_context_pack_v1(
    scene_text: str,
    candidates: Sequence[Mapping[str, Any]],
    context: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    limit = _pack_limit(context)
    ranked = rank_worldbook_candidates_v1(scene_text, candidates, context)
    selected = _canonicalize_selected_pack(ranked[:limit])
    return {
        "selected_candidates": [_public_candidate(candidate) for candidate in selected],
        "selected_ids": [str(candidate["id"]) for candidate in selected],
        "pack_limit": limit,
        "ranked_candidates": [_public_candidate(candidate) for candidate in ranked],
    }


def evaluate_worldbook_context_pack_v1(
    scene_text: str,
    candidates: Sequence[Mapping[str, Any]],
    context: Optional[Mapping[str, Any]] = None,
) -> Dict[str, Any]:
    pack = [_normalize_candidate(candidate) for candidate in candidates]
    if not pack:
        return {
            "candidate_count": 0,
            "bounded_pack_size": 0,
            "relevance_score": 0.0,
            "precision_score": 0.0,
            "selected_ids": [],
            "issues": [
                {"code": "low_relevance_precision", "severity": "high", "reason": "empty_pack", "metric": 0.0},
                {"code": "missing_character_slice", "severity": "medium", "reason": "empty_pack", "metric": 0.0},
                {"code": "missing_setting_slice", "severity": "medium", "reason": "empty_pack", "metric": 0.0},
            ],
            "context_summary": "candidate_count=0; relevance=0.0000; precision=0.0000; issues=low_relevance_precision",
            "ranked_candidates": [],
        }

    query_terms = _query_terms(scene_text, context)
    candidate_scores = []
    matches = 0
    character_hit = False
    setting_hit = False
    for candidate in pack:
        score = _candidate_score(candidate, query_terms, context)
        candidate_scores.append(score)
        matched_terms = [term for term in query_terms if term and term in candidate["search_blob"]]
        if matched_terms:
            matches += 1
        if any(name in candidate["search_blob"] for name in _normalized_sequence((context or {}).get("character_names") or [])):
            character_hit = True
        if any(term in candidate["search_blob"] for term in _normalized_sequence((context or {}).get("setting_terms") or [])):
            setting_hit = True

    relevance_score = _round01(sum(candidate_scores) / float(len(candidate_scores)))
    precision_score = _round01(matches / float(len(pack)))
    issues = _collect_issues(
        candidate_count=len(pack),
        limit=_pack_limit(context),
        relevance_score=relevance_score,
        precision_score=precision_score,
        character_hit=character_hit,
        setting_hit=setting_hit,
    )
    ranked = rank_worldbook_candidates_v1(scene_text, pack, context)
    return {
        "candidate_count": len(pack),
        "bounded_pack_size": len(pack),
        "relevance_score": relevance_score,
        "precision_score": precision_score,
        "selected_ids": [str(candidate["id"]) for candidate in pack],
        "issues": issues,
        "context_summary": (
            f"candidate_count={len(pack)}; relevance={relevance_score:.4f}; "
            f"precision={precision_score:.4f}; issues={','.join(issue['code'] for issue in issues) or 'none'}"
        ),
        "ranked_candidates": [_public_candidate(candidate) for candidate in ranked],
    }


def _normalize_candidate(raw: Mapping[str, Any]) -> Dict[str, Any]:
    entity_id = str(raw.get("id") or raw.get("entity_id") or raw.get("worldbook_id") or "").strip()
    entity_type = str(raw.get("entity_type") or raw.get("type") or "concept").strip().lower()
    name = str(raw.get("name") or raw.get("title") or entity_id or "unknown").strip()
    summary = str(raw.get("summary") or raw.get("description") or "").strip()
    tags = [str(tag).strip().lower() for tag in (raw.get("tags") or []) if str(tag).strip()]
    search_blob = " ".join([name.lower(), summary.lower(), " ".join(tags)]).strip()
    return {
        "id": entity_id or name.lower().replace(" ", "-"),
        "entity_type": entity_type,
        "name": name,
        "summary": summary,
        "tags": tags,
        "search_blob": search_blob,
    }


def _query_terms(scene_text: str, context: Optional[Mapping[str, Any]]) -> List[str]:
    parts = [scene_text or ""]
    for key in ("focus_terms", "setting_terms", "character_names", "scene_tags"):
        values = (context or {}).get(key) or []
        if isinstance(values, Sequence) and not isinstance(values, (str, bytes)):
            parts.extend(str(value) for value in values)
    words = re.findall(r"[a-zA-Z]{3,}", " ".join(parts).lower())
    seen: List[str] = []
    for word in words:
        if word in _STOPWORDS or word in seen:
            continue
        seen.append(word)
    return seen


def _candidate_score(
    candidate: Mapping[str, Any],
    query_terms: Sequence[str],
    context: Optional[Mapping[str, Any]],
) -> float:
    search_blob = str(candidate.get("search_blob", ""))
    term_hits = sum(1 for term in query_terms if term and term in search_blob)
    overlap = term_hits / float(max(len(query_terms), 1))
    type_bonus = 0.0
    preferred_types = [str(value).strip().lower() for value in ((context or {}).get("preferred_entity_types") or []) if str(value).strip()]
    if str(candidate.get("entity_type")) in preferred_types:
        type_bonus += 0.10
    character_names = _normalized_sequence((context or {}).get("character_names") or [])
    if any(name in search_blob for name in character_names):
        type_bonus += 0.08
    setting_terms = _normalized_sequence((context or {}).get("setting_terms") or [])
    if any(term in search_blob for term in setting_terms):
        type_bonus += 0.08
    tag_bonus = min(len(set(candidate.get("tags", [])) & set(query_terms)) * 0.04, 0.12)
    return _round01(overlap + type_bonus + tag_bonus)


def _collect_issues(
    *,
    candidate_count: int,
    limit: int,
    relevance_score: float,
    precision_score: float,
    character_hit: bool,
    setting_hit: bool,
) -> List[Dict[str, Any]]:
    issues: Dict[str, Dict[str, Any]] = {}
    if relevance_score < _RELEVANCE_THRESHOLD or precision_score < _PRECISION_THRESHOLD:
        issues["low_relevance_precision"] = {
            "code": "low_relevance_precision",
            "severity": "medium",
            "reason": "relevance_or_precision_below_threshold",
            "metric": min(relevance_score, precision_score),
        }
    if not character_hit:
        issues["missing_character_slice"] = {
            "code": "missing_character_slice",
            "severity": "medium",
            "reason": "character_anchor_not_present",
            "metric": 0.0,
        }
    if not setting_hit:
        issues["missing_setting_slice"] = {
            "code": "missing_setting_slice",
            "severity": "medium",
            "reason": "setting_anchor_not_present",
            "metric": 0.0,
        }
    if candidate_count > limit:
        issues["pack_overflow_risk"] = {
            "code": "pack_overflow_risk",
            "severity": "low",
            "reason": "candidate_count_exceeds_pack_limit",
            "metric": float(candidate_count),
        }
    return [issues[code] for code in _ISSUE_ORDER if code in issues]


def _pack_limit(context: Optional[Mapping[str, Any]]) -> int:
    limit = int((context or {}).get("max_context_items", _PACK_LIMIT) or _PACK_LIMIT)
    return max(1, min(limit, 5))


def _normalized_sequence(values: Sequence[Any]) -> List[str]:
    return [str(value).strip().lower() for value in values if str(value).strip()]


def _public_candidate(candidate: Mapping[str, Any]) -> Dict[str, Any]:
    return {
        "id": str(candidate.get("id", "")),
        "entity_type": str(candidate.get("entity_type", "")),
        "name": str(candidate.get("name", "")),
        "summary": str(candidate.get("summary", "")),
        "tags": list(candidate.get("tags", [])),
        "score": float(candidate.get("score", 0.0) or 0.0),
    }


def _canonicalize_selected_pack(candidates: Sequence[Mapping[str, Any]]) -> List[Dict[str, Any]]:
    # Preserve the chosen subset, but normalize presentation order so character and
    # location anchors appear ahead of lower-priority slices when scores are close.
    normalized = [dict(candidate) for candidate in candidates]
    normalized.sort(
        key=lambda item: (
            _TYPE_PRIORITY.get(str(item.get("entity_type", "")), 99),
            -float(item.get("score", 0.0) or 0.0),
            str(item.get("id", "")),
        )
    )
    return normalized


def _round01(value: float) -> float:
    return round(max(0.0, min(1.0, value)), 4)


__all__ = [
    "build_worldbook_context_pack_v1",
    "evaluate_worldbook_context_pack_v1",
    "rank_worldbook_candidates_v1",
]
