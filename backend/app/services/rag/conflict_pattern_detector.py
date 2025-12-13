from __future__ import annotations

import copy
from typing import Any, Dict, Iterable, List, Mapping, Sequence

DEFAULT_STRONG_THRESHOLD = 0.72
DEFAULT_WEAK_THRESHOLD = 0.45
DEFAULT_CUMULATIVE_THRESHOLD = 1.2

# Controlled taxonomy keywords (NS-RAG-044-B). Order is stable for deterministic output.
TAXONOMY_KEYWORDS: Dict[str, Sequence[str]] = {
    "character-vs-character": ("fight", "attack", "clash", "argue", "confront", "betray"),
    "character-vs-self": ("doubt", "regret", "fear", "hesitate", "guilt", "struggle"),
    "character-vs-environment/force": ("storm", "earthquake", "fire", "flood", "collapse", "hazard"),
    "character-vs-system/institution": ("authority", "law", "regime", "police", "court", "censored"),
    "power-imbalance": ("order", "command", "obey", "boss", "superior", "kneel"),
    "threat-counteraction": ("threaten", "threat", "warn", "resist", "counter", "defy"),
}

THREAT_WORDS: Sequence[str] = ("threat", "threaten", "warn", "menace")
COUNTERACTION_WORDS: Sequence[str] = ("resist", "counter", "block", "defy", "parry", "push back")
POWER_SHIFT_WORDS: Sequence[str] = ("kneel", "obey", "surrender", "dominate", "submit")


def detect_conflicts(segments: Iterable[Mapping[str, Any]]) -> List[Dict[str, Any]]:
    """
    Lightweight lexical conflict detector.
    Extracts conflict_signals per NS-RAG-044 taxonomy with deterministic scoring.
    """

    signals: List[Dict[str, Any]] = []
    for idx, segment in enumerate(segments or []):
        if not isinstance(segment, Mapping):
            continue
        text = _segment_text(segment)
        lowered = text.lower()
        segment_id = str(segment.get("id") or segment.get("segment_id") or f"segment-{idx}")
        source_refs = copy.deepcopy(segment.get("source_refs") or [])
        actors = _extract_sequence(segment.get("actors") or segment.get("participants"))
        power_delta = _resolve_power_delta(segment, lowered)
        threat_present = any(word in lowered for word in THREAT_WORDS)
        counter_present = any(word in lowered for word in COUNTERACTION_WORDS)

        for taxonomy, keywords in TAXONOMY_KEYWORDS.items():
            matched = _matched_keywords(lowered, keywords)
            if not matched:
                continue

            score = _score_from_matches(matched)
            if taxonomy == "power-imbalance" and power_delta is not None:
                score = max(score, min(1.0, 0.35 + abs(power_delta)))
            if taxonomy == "threat-counteraction" and threat_present:
                score = max(score, 0.5 if counter_present else 0.4)

            gate_state = _gate_state(score, DEFAULT_STRONG_THRESHOLD, DEFAULT_WEAK_THRESHOLD)
            signal: Dict[str, Any] = {
                "signal_id": f"{segment_id}:{taxonomy}",
                "taxonomy": taxonomy,
                "segment_id": segment_id,
                "source_refs": source_refs,
                "actors": actors,
                "power_delta": power_delta,
                "threat_only": threat_present and not counter_present if taxonomy.startswith("threat") else None,
                "counteraction_present": counter_present if taxonomy.startswith("threat") else None,
                "normalized_score": score,
                "gate_state": gate_state,
                "evidence": {"keywords": matched},
            }
            signals.append(signal)

    return signals


def compute_conflict_features(
    conflict_signals: Iterable[Mapping[str, Any]], ruleset: Mapping[str, Any]
) -> List[Dict[str, Any]]:
    """
    Apply ruleset gating (strong/weak/cumulative) to conflict_signals and emit conflict_features.
    Pure function; does not mutate inputs.
    """

    strong_threshold, weak_threshold, cumulative_threshold = _resolve_thresholds(ruleset)
    weight_profile_id = _resolve_weight_profile_id(ruleset)
    ruleset_version = _resolve_ruleset_version(ruleset)

    features: List[Dict[str, Any]] = []
    taxonomy_score: Dict[str, float] = {}
    has_strong: Dict[str, bool] = {}

    for idx, signal in enumerate(conflict_signals or []):
        if not isinstance(signal, Mapping):
            continue
        taxonomy = str(signal.get("taxonomy") or signal.get("taxonomy_label") or signal.get("category") or "").strip()
        if not taxonomy:
            continue

        normalized_score = _clamp(
            signal.get("normalized_score") or signal.get("score") or signal.get("intensity") or 0.0
        )
        if normalized_score <= 0:
            continue

        gate_state = _gate_state(normalized_score, strong_threshold, weak_threshold)
        feature: Dict[str, Any] = {
            "feature_id": str(signal.get("feature_id") or signal.get("signal_id") or f"feature-{idx}"),
            "taxonomy": taxonomy,
            "normalized_score": normalized_score,
            "gate_state": gate_state,
            "power_delta": signal.get("power_delta"),
            "threat_only": signal.get("threat_only"),
            "counteraction_present": signal.get("counteraction_present"),
            "source_refs": copy.deepcopy(signal.get("source_refs") or signal.get("source_ids") or []),
            "segment_id": signal.get("segment_id") or signal.get("source_segment") or signal.get("id"),
        }

        if weight_profile_id is not None:
            feature["weight_profile_id"] = weight_profile_id
        if ruleset_version is not None:
            feature["ruleset_version"] = ruleset_version
        if signal.get("coverage_flag") or signal.get("cumulative_flag"):
            feature["coverage_flag"] = True

        taxonomy_score[taxonomy] = taxonomy_score.get(taxonomy, 0.0) + normalized_score
        has_strong[taxonomy] = has_strong.get(taxonomy, False) or gate_state == "strong"
        features.append(feature)

    for taxonomy, total in taxonomy_score.items():
        if total >= cumulative_threshold and not has_strong.get(taxonomy, False):
            for feat in features:
                if feat.get("taxonomy") != taxonomy:
                    continue
                feat["gate_state"] = "strong"
                feat["cumulative_flag"] = True
                feat["coverage_flag"] = True

    for feat in features:
        if feat.get("gate_state") == "strong" and "coverage_flag" not in feat:
            feat["coverage_flag"] = False

    return features


def _segment_text(segment: Mapping[str, Any]) -> str:
    for key in ("text", "content", "body"):
        if key in segment:
            return str(segment.get(key) or "")
    return ""


def _matched_keywords(text: str, keywords: Iterable[str]) -> List[str]:
    matches = [kw for kw in keywords if kw in text]
    matches.sort()
    return matches


def _score_from_matches(matches: Sequence[str]) -> float:
    if not matches:
        return 0.0
    score = 0.35 + 0.18 * len(matches)
    return _clamp(score)


def _gate_state(score: float, strong_threshold: float, weak_threshold: float) -> str:
    if score >= strong_threshold:
        return "strong"
    if score >= weak_threshold:
        return "weak"
    return "very_weak"


def _resolve_thresholds(ruleset: Mapping[str, Any]) -> tuple[float, float, float]:
    gate_profile = (ruleset or {}).get("gate_profile") or {}
    strong_gate = gate_profile.get("strong_conflict_gate") if isinstance(gate_profile, Mapping) else None
    weak_gate = gate_profile.get("weak_conflict_gate") if isinstance(gate_profile, Mapping) else None
    cumulative_gate = gate_profile.get("cumulative_conflict_gate") if isinstance(gate_profile, Mapping) else None

    strong_threshold = _clamp(
        (strong_gate or {}).get("threshold") if isinstance(strong_gate, Mapping) else DEFAULT_STRONG_THRESHOLD
    )
    weak_threshold = _clamp(
        (weak_gate or {}).get("threshold") if isinstance(weak_gate, Mapping) else DEFAULT_WEAK_THRESHOLD
    )
    cumulative_threshold = _clamp(
        (cumulative_gate or {}).get("threshold")
        if isinstance(cumulative_gate, Mapping)
        else DEFAULT_CUMULATIVE_THRESHOLD,
        DEFAULT_WEAK_THRESHOLD,
        10.0,
    )
    return strong_threshold, weak_threshold, cumulative_threshold


def _resolve_weight_profile_id(ruleset: Mapping[str, Any]) -> str | None:
    if not ruleset:
        return None
    profile = ruleset.get("weight_profile") or ruleset.get("weight_profile_id")
    if isinstance(profile, Mapping):
        return str(profile.get("id") or profile.get("name") or "")
    if profile is not None:
        return str(profile)
    return None


def _resolve_ruleset_version(ruleset: Mapping[str, Any]) -> str | None:
    if not ruleset:
        return None
    version = ruleset.get("version") or ruleset.get("ruleset_version")
    if version is None:
        return None
    return str(version)


def _resolve_power_delta(segment: Mapping[str, Any], lowered_text: str) -> float | None:
    if "power_delta" in segment:
        try:
            return float(segment.get("power_delta"))
        except (TypeError, ValueError):
            return None
    if any(word in lowered_text for word in POWER_SHIFT_WORDS):
        return 0.35
    return None


def _extract_sequence(value: Any) -> List[Any]:
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        return list(value)
    return []


def _clamp(value: Any, minimum: float = 0.0, maximum: float = 1.0) -> float:
    try:
        numeric = float(value)
    except (TypeError, ValueError):
        numeric = 0.0
    return max(minimum, min(maximum, numeric))


__all__ = ["detect_conflicts", "compute_conflict_features"]
