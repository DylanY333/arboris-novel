from __future__ import annotations

import copy
import hashlib
import json
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

SceneTemplate = Dict[str, Any]

CONTROLLED_SCENE_TYPES: Dict[str, Tuple[str, ...]] = {
    "setup": ("setup", "introduction"),
    "reveal": ("reveal", "discovery"),
    "confrontation": ("confrontation", "showdown", "clash"),
    "escalation": ("escalation", "rising_tension"),
    "resolution": ("resolution", "denouement", "payoff"),
    "twist": ("twist", "surprise", "midpoint/turn"),
}

VALENCE_BY_TAXONOMY: Dict[str, float] = {
    "setup": 0.05,
    "escalation": 0.28,
    "midpoint_turn": 0.1,
    "midpoint": 0.1,
    "turn": 0.12,
    "crisis_drop": -0.35,
    "crisis": -0.3,
    "drop": -0.35,
    "payoff_resolution": 0.5,
    "payoff": 0.45,
    "resolution": 0.5,
}


class TemplateRegistry:
    """
    Minimal in-memory registry for SceneTemplates.
    Stores templates by template_id without external side effects.
    """

    def __init__(self) -> None:
        self._templates: Dict[str, SceneTemplate] = {}

    def register_template(self, scene_template: Mapping[str, Any]) -> str:
        template_copy: SceneTemplate = copy.deepcopy(dict(scene_template))
        template_id = str(template_copy.get("template_id") or template_copy.get("id") or "").strip()
        if not template_id:
            raise ValueError("template_id is required for registration")
        self._templates[template_id] = template_copy
        return template_id

    def get_template(self, template_id: str) -> Optional[SceneTemplate]:
        if template_id in self._templates:
            return copy.deepcopy(self._templates[template_id])
        return None

    def clear(self) -> None:
        self._templates.clear()


default_registry = TemplateRegistry()


def build_template(pattern_payload: Mapping[str, Any], knowledge_entries: Sequence[Mapping[str, Any]]) -> SceneTemplate:
    """
    Deterministic Template Builder v2 core assembler (NS-RAG-045).
    Consumes pattern_payload + knowledge_entries and returns a normalized SceneTemplate dict.
    """

    payload = copy.deepcopy(pattern_payload or {})
    knowledge = copy.deepcopy(list(knowledge_entries or []))

    scene_type, normalized_from = _normalize_scene_type(payload.get("scene_type"))
    beats = _extract_beats(payload.get("beats") or payload.get("segments") or [])
    conflict_features = _extract_conflict_features(payload)
    pattern_features, knowledge_refs = _assemble_pattern_features(payload, knowledge, scene_type)
    emotional_valence = _compute_emotional_valence(beats, payload.get("ce_signals"))
    source_refs = _collect_source_refs(payload, beats, knowledge_refs)
    template_id = _build_template_id(
        scene_type=scene_type,
        beats=beats,
        pattern_features=pattern_features,
        knowledge_refs=knowledge_refs,
        conflict_features=conflict_features,
        normalized_from=normalized_from,
    )

    template: SceneTemplate = {
        "template_id": template_id,
        "scene_type": scene_type,
        "beats": beats,
        "conflict_features": conflict_features,
        "pattern_features": pattern_features,
        "emotional_valence": emotional_valence,
        "source_refs": source_refs,
        "knowledge_refs": knowledge_refs,
    }
    if normalized_from:
        template["normalized_from"] = normalized_from
    return template


def _normalize_scene_type(scene_type: Any) -> Tuple[str, Optional[str]]:
    text = _normalize_label(scene_type)
    if not text:
        return "unknown", None
    for canonical, aliases in CONTROLLED_SCENE_TYPES.items():
        normalized_aliases = tuple(_normalize_label(a) for a in aliases)
        if text == canonical or text in normalized_aliases:
            normalized_from = None if text == canonical else text
            return canonical, normalized_from
    return text, None


def _extract_beats(beats_payload: Any) -> List[Dict[str, Any]]:
    if not isinstance(beats_payload, Sequence) or isinstance(beats_payload, (str, bytes)):
        return []
    beats: List[Dict[str, Any]] = []
    for idx, beat in enumerate(beats_payload):
        if not isinstance(beat, Mapping):
            continue
        beat_copy: Dict[str, Any] = copy.deepcopy(beat)
        beat_copy["beat_id"] = str(beat_copy.get("beat_id") or beat_copy.get("id") or f"beat-{idx}")
        taxonomy = beat_copy.get("taxonomy") or beat_copy.get("label") or beat_copy.get("name") or beat_copy.get("type")
        beat_copy["taxonomy"] = str(taxonomy or "unknown")

        offsets = beat_copy.get("offsets") or {}
        start = int(offsets.get("start") or beat_copy.get("start_offset") or 0)
        end = int(offsets.get("end") or beat_copy.get("end_offset") or start)
        beat_copy["offsets"] = {"start": start, "end": end}

        ce_signals = beat_copy.get("ce_signals") or []
        if isinstance(ce_signals, Mapping) or isinstance(ce_signals, (str, bytes)):
            ce_signals = [ce_signals]
        beat_copy["ce_signals"] = list(ce_signals)

        pattern_refs = beat_copy.get("pattern_refs") or beat_copy.get("pattern_features") or []
        beat_copy["pattern_refs"] = list(pattern_refs) if isinstance(pattern_refs, Sequence) else []
        beats.append(beat_copy)

    beats.sort(key=lambda b: b.get("offsets", {}).get("start", 0))
    return beats


def _extract_conflict_features(payload: Mapping[str, Any]) -> List[Dict[str, Any]]:
    features: List[Dict[str, Any]] = []
    candidates: List[Any] = []
    for key in ("conflict_features", "conflict_signals", "rule_evaluations"):
        if payload.get(key):
            candidates.extend(payload[key])

    for item in candidates:
        if not isinstance(item, Mapping):
            continue
        copy_item: Dict[str, Any] = copy.deepcopy(item)
        taxonomy = copy_item.get("taxonomy") or copy_item.get("taxonomy_label") or copy_item.get("category")
        copy_item["taxonomy"] = str(taxonomy or "")

        score = copy_item.get("normalized_score")
        if score is None:
            score = copy_item.get("score") or copy_item.get("intensity") or 0.0
        copy_item["normalized_score"] = float(score)

        gate = copy_item.get("gate_state") or copy_item.get("gate") or "weak"
        copy_item["gate_state"] = str(gate)
        features.append(copy_item)

    return features


def _assemble_pattern_features(
    payload: Mapping[str, Any],
    knowledge_entries: Sequence[Mapping[str, Any]],
    scene_type: str,
) -> Tuple[List[Dict[str, Any]], List[str]]:
    features: List[Dict[str, Any]] = []
    knowledge_refs: List[str] = []

    for feat in payload.get("pattern_features") or []:
        features.append(_normalize_pattern_feature(feat, source="pattern_payload"))

    for entry in knowledge_entries:
        if not isinstance(entry, Mapping):
            continue
        knowledge_id = str(entry.get("id") or entry.get("name") or "") or None
        applicability = entry.get("applicability") or {}
        if applicability and not _applicability_matches(applicability, scene_type):
            continue
        if knowledge_id:
            knowledge_refs.append(knowledge_id)

        for key, label in (
            ("pattern_features", None),
            ("hook_patterns", "hook"),
            ("pacing_patterns", "pacing"),
            ("conflict_patterns", "conflict"),
        ):
            for feat in entry.get(key) or []:
                features.append(
                    _normalize_pattern_feature(
                        feat,
                        source="knowledge_library",
                        knowledge_id=knowledge_id,
                        category=label,
                    )
                )

    features = _dedupe_features(features)
    knowledge_refs = [ref for ref in knowledge_refs if ref]
    knowledge_refs = list(dict.fromkeys(knowledge_refs))
    return features, knowledge_refs


def _normalize_pattern_feature(
    feature: Any,
    *,
    source: str,
    knowledge_id: Optional[str] = None,
    category: Optional[str] = None,
) -> Dict[str, Any]:
    if isinstance(feature, Mapping):
        normalized = copy.deepcopy(feature)
    else:
        normalized = {"feature": feature}
    normalized.setdefault("source", source)
    if knowledge_id:
        normalized.setdefault("knowledge_id", knowledge_id)
    if category:
        normalized.setdefault("category", category)
    return normalized


def _dedupe_features(features: Sequence[Mapping[str, Any]]) -> List[Dict[str, Any]]:
    seen = set()
    deduped: List[Dict[str, Any]] = []
    for feat in features:
        if not isinstance(feat, Mapping):
            continue
        name = _extract_feature_name(feat)
        key = (
            name,
            feat.get("source"),
            feat.get("category"),
            feat.get("knowledge_id"),
        )
        if key in seen:
            continue
        seen.add(key)
        deduped.append(copy.deepcopy(dict(feat)))
    return deduped


def _compute_emotional_valence(beats: Sequence[Mapping[str, Any]], ce_signals: Any) -> Dict[str, Any]:
    if not beats:
        return {"curve": [], "aggregate": 0.0, "trend": "flat", "ce_signal_refs": []}

    curve: List[Dict[str, Any]] = []
    ce_refs = _collect_ce_signal_refs(ce_signals)
    for idx, beat in enumerate(beats):
        taxonomy_norm = _normalize_label(beat.get("taxonomy"))
        base = VALENCE_BY_TAXONOMY.get(taxonomy_norm, 0.1)
        bonus = 0.02 * len(beat.get("ce_signals") or [])
        value = round(base + bonus, 3)
        curve.append(
            {
                "beat_id": beat.get("beat_id") or f"beat-{idx}",
                "value": value,
                "taxonomy": beat.get("taxonomy"),
            }
        )

    aggregate = round(sum(item["value"] for item in curve) / len(curve), 3)
    trend = "rising" if curve[-1]["value"] >= curve[0]["value"] else "falling"
    return {"curve": curve, "aggregate": aggregate, "trend": trend, "ce_signal_refs": ce_refs}


def _collect_source_refs(
    payload: Mapping[str, Any],
    beats: Sequence[Mapping[str, Any]],
    knowledge_refs: Sequence[str],
) -> List[Dict[str, Any]]:
    refs: List[Dict[str, Any]] = []
    for ref in payload.get("source_refs") or []:
        if isinstance(ref, Mapping):
            refs.append(copy.deepcopy(ref))
        else:
            refs.append({"ref": ref})

    if not refs:
        for beat in beats:
            for ref in beat.get("source_refs") or []:
                if isinstance(ref, Mapping):
                    refs.append(copy.deepcopy(ref))

    for knowledge_id in knowledge_refs:
        refs.append({"knowledge_id": knowledge_id})

    seen = set()
    deduped: List[Dict[str, Any]] = []
    for ref in refs:
        serialized = json.dumps(ref, sort_keys=True, default=str)
        if serialized in seen:
            continue
        seen.add(serialized)
        deduped.append(ref)
    return deduped


def _build_template_id(
    *,
    scene_type: str,
    beats: Sequence[Mapping[str, Any]],
    pattern_features: Sequence[Mapping[str, Any]],
    knowledge_refs: Sequence[str],
    conflict_features: Sequence[Mapping[str, Any]],
    normalized_from: Optional[str],
) -> str:
    signature = {
        "scene_type": scene_type,
        "normalized_from": normalized_from,
        "beats": [
            (
                _normalize_label(beat.get("taxonomy")),
                beat.get("offsets", {}).get("start"),
                beat.get("offsets", {}).get("end"),
            )
            for beat in beats
        ],
        "pattern_features": sorted(_extract_feature_name(feat) for feat in pattern_features),
        "knowledge_refs": sorted(knowledge_refs),
        "conflicts": sorted(
            (
                _normalize_label(cf.get("taxonomy")),
                round(float(cf.get("normalized_score", 0.0)), 4),
                str(cf.get("gate_state") or ""),
            )
            for cf in conflict_features
        ),
    }
    raw = json.dumps(signature, sort_keys=True, default=str)
    digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12]
    return f"tpl-{scene_type}-{digest}"


def _collect_ce_signal_refs(ce_signals: Any) -> List[str]:
    refs: List[str] = []
    if isinstance(ce_signals, Mapping):
        for items in ce_signals.values():
            if not isinstance(items, Sequence) or isinstance(items, (str, bytes)):
                continue
            for item in items:
                if isinstance(item, Mapping) and item.get("id"):
                    refs.append(str(item["id"]))
    return list(dict.fromkeys(refs))


def _applicability_matches(applicability: Mapping[str, Any], scene_type: str) -> bool:
    scene_candidates: List[str] = []
    for key in ("scene_type", "scene_types"):
        value = applicability.get(key)
        if isinstance(value, str):
            scene_candidates.append(_normalize_label(value))
        elif isinstance(value, Sequence):
            scene_candidates.extend(_normalize_label(v) for v in value)
    if not scene_candidates:
        return True
    return _normalize_label(scene_type) in scene_candidates


def _extract_feature_name(feature_obj: Any) -> str:
    if isinstance(feature_obj, Mapping):
        return str(
            feature_obj.get("feature")
            or feature_obj.get("name")
            or feature_obj.get("label")
            or feature_obj.get("id")
            or ""
        )
    return str(feature_obj or "")


def _normalize_label(label: Any) -> str:
    text = str(label or "").strip().lower()
    for sep in (" ", "-", "/"):
        text = text.replace(sep, "_")
    return text


__all__ = ["build_template", "TemplateRegistry", "default_registry"]
