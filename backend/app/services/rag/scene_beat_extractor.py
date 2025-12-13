from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Sequence, Tuple, Union

# Canonical taxonomy per NS-RAG-043; no aliases allowed.
ALLOWED_TAXONOMY: Tuple[str, ...] = ("setup", "escalation", "midpoint", "crisis", "payoff")

CONFLICT_KEYWORDS: Tuple[str, ...] = (
    "fight",
    "battle",
    "threat",
    "attack",
    "danger",
    "blood",
    "chase",
    "kill",
    "trap",
    "explode",
    "panic",
    "fear",
    "risk",
    "pressure",
    "argue",
    "shout",
    "betray",
    "wound",
    "crash",
)
TURN_KEYWORDS: Tuple[str, ...] = (
    "however",
    "but",
    "suddenly",
    "twist",
    "reveal",
    "unexpected",
    "until",
    "instead",
    "yet",
    "turn",
    "surprise",
    "shift",
    "flip",
)
RESOLUTION_KEYWORDS: Tuple[str, ...] = (
    "finally",
    "resolve",
    "calm",
    "relief",
    "safe",
    "escape",
    "peace",
    "settle",
    "closure",
    "quiet",
    "accept",
    "reward",
    "hug",
    "breathe",
)


@dataclass
class Segment:
    segment_id: str
    text: str
    offset: int
    source_refs: List[Dict[str, Any]] = field(default_factory=list)
    signals: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Beat:
    beat_type: str
    start_segment_index: int
    end_segment_index: int
    notes: str = ""

    def to_dict(self) -> Dict[str, Any]:
        data: Dict[str, Any] = {
            "beat_type": self.beat_type,
            "start_segment_index": self.start_segment_index,
            "end_segment_index": self.end_segment_index,
        }
        if self.notes:
            data["notes"] = self.notes
        return data


@dataclass
class _SegmentProfile:
    position: float
    tension: float
    conflict: float
    twist: float
    resolution: float
    dialogue_ratio: float
    drop: float = 0.0


def extract_beats(
    scene_or_segments: Union[Sequence[Union[Segment, Dict[str, Any]]], Dict[str, Any]],
    segments: Sequence[Union[Segment, Dict[str, Any]]] | None = None,
) -> List[Beat]:
    """
    Deterministic, rule-based beats extractor (NS-RAG-043).

    Accepts a scene payload + segments or a bare sequence of segments. Emits
    canonical beats using the fixed taxonomy and degraded/partial output when
    evidence is insufficient.
    """
    # Support legacy calls that only pass segments.
    if segments is None and isinstance(scene_or_segments, Sequence) and not isinstance(
        scene_or_segments, (str, bytes, bytearray)
    ):
        raw_segments = scene_or_segments
    else:
        raw_segments = segments or []

    normalized_segments = _normalize_segments(raw_segments)
    if not normalized_segments:
        return []

    profiles = _profile_segments(normalized_segments)
    beat_order = _decide_sequence(normalized_segments, profiles)
    beat_indices = _select_indices(beat_order, profiles)

    beats: List[Beat] = []
    for beat_type, seg_index in zip(beat_order, beat_indices):
        beats.append(_build_beat(beat_type, seg_index, normalized_segments))

    return beats


def _normalize_segments(raw_segments: Sequence[Union[Segment, Dict[str, Any]]]) -> List[Segment]:
    normalized: List[Segment] = []
    cursor = 0
    for idx, raw in enumerate(raw_segments):
        if isinstance(raw, Segment):
            seg = Segment(
                segment_id=raw.segment_id or f"seg-{idx}",
                text=str(raw.text or ""),
                offset=int(raw.offset) if raw.offset is not None else cursor,
                source_refs=list(raw.source_refs or []),
                signals=dict(raw.signals or {}),
            )
        else:
            seg_id = _get_value(raw, "segment_id") or _get_value(raw, "id") or f"seg-{idx}"
            text = str(_get_value(raw, "text") or "")
            offset = _get_value(raw, "offset")
            source_refs = _get_value(raw, "source_refs") or _get_value(raw, "source_ref") or []
            signals = _get_value(raw, "signals") or {}

            if offset is None:
                offset = cursor
            if isinstance(source_refs, dict):
                source_refs = [source_refs]

            seg = Segment(
                segment_id=str(seg_id),
                text=text,
                offset=int(offset),
                source_refs=list(source_refs) if isinstance(source_refs, list) else [],
                signals=dict(signals) if isinstance(signals, dict) else {},
            )
        cursor = seg.offset + len(seg.text)
        normalized.append(seg)

    normalized.sort(key=lambda seg: seg.offset)
    for idx, seg in enumerate(normalized):
        if not seg.segment_id:
            seg.segment_id = f"seg-{idx}"
    return normalized


def _profile_segments(segments: Sequence[Segment]) -> List[_SegmentProfile]:
    start_offset = min(seg.offset for seg in segments)
    end_offset = max(seg.offset + len(seg.text) for seg in segments)
    span = max(end_offset - start_offset, 1)

    profiles: List[_SegmentProfile] = []
    for seg in segments:
        position = max(min((seg.offset - start_offset) / span, 1.0), 0.0)
        tension, conflict, twist, resolution, dialogue_ratio = _extract_features(seg)
        profiles.append(
            _SegmentProfile(
                position=position,
                tension=tension,
                conflict=conflict,
                twist=twist,
                resolution=resolution,
                dialogue_ratio=dialogue_ratio,
            )
        )

    for idx, profile in enumerate(profiles):
        next_tension = profiles[idx + 1].tension if idx + 1 < len(profiles) else profile.tension
        profile.drop = max(profile.tension - next_tension, 0.0)

    return profiles


def _extract_features(segment: Segment) -> Tuple[float, float, float, float, float]:
    text = segment.text or ""
    lowered = text.lower()
    length = max(len(text), 1)

    conflict_hits = _keyword_score(lowered, CONFLICT_KEYWORDS, weight=0.08, cap=0.8)
    turn_hits = _keyword_score(lowered, TURN_KEYWORDS, weight=0.1, cap=0.8)
    resolution_hits = _keyword_score(lowered, RESOLUTION_KEYWORDS, weight=0.08, cap=0.7)
    exclaim = text.count("!") * 0.05
    question = text.count("?") * 0.03
    dialogue_marks = text.count('"') + text.count("「") + text.count("」") + text.count("“") + text.count("”")
    dialogue_ratio = min(dialogue_marks / length, 0.25)
    base_length = min(length / 400, 1.0) * 0.1

    conflict_signal = 0.0
    if isinstance(segment.signals, dict):
        conflict_signal = float(segment.signals.get("conflict") or segment.signals.get("conflict_score") or 0.0)

    tension = min(base_length + exclaim + question + (conflict_hits * 0.5) + (dialogue_ratio * 0.2) + conflict_signal * 0.5, 1.0)
    conflict = min(conflict_hits + conflict_signal * 0.7 + dialogue_ratio * 0.2, 1.0)
    resolution = min(resolution_hits + max(0.0, 0.25 - conflict), 1.0)

    return tension, conflict, turn_hits, resolution, dialogue_ratio


def _decide_sequence(segments: Sequence[Segment], profiles: Sequence[_SegmentProfile]) -> List[str]:
    count = len(segments)
    if count <= 0:
        return []
    if count == 1:
        return ["setup"]
    if count == 2:
        return ["setup", "payoff"]

    max_conflict = max(p.conflict for p in profiles)
    max_resolution = max(p.resolution for p in profiles)
    max_twist = max(p.twist for p in profiles)
    avg_tension = sum(p.tension for p in profiles) / count

    if count == 3:
        if max_twist >= 0.25 and avg_tension >= 0.1:
            return ["setup", "midpoint", "payoff"]
        return ["setup", "escalation", "payoff"]

    if count == 4:
        middle_pick = "midpoint" if max_twist >= 0.25 else "escalation"
        crisis_pick = "crisis" if max_conflict >= max(max_twist, 0.35) else None
        insert_pick = crisis_pick or middle_pick
        beats = ["setup", "escalation"]
        if insert_pick != "escalation":
            beats.append(insert_pick)
        beats.append("payoff")
        seen = set()
        ordered: List[str] = []
        for beat in beats:
            if beat not in seen:
                ordered.append(beat)
                seen.add(beat)
        if len(ordered) > 4:
            ordered = ordered[:3] + ["payoff"]
        return ordered

    # count >= 5
    if max_conflict >= 0.25 and max_resolution >= 0.12:
        return list(ALLOWED_TAXONOMY)

    beats = ["setup", "escalation"]
    if max_twist >= 0.2:
        beats.append("midpoint")
    if max_conflict >= 0.35:
        beats.append("crisis")
    beats.append("payoff")

    seen = set()
    ordered = []
    for beat in beats:
        if beat not in seen:
            ordered.append(beat)
            seen.add(beat)
    return ordered


def _select_indices(order: Sequence[str], profiles: Sequence[_SegmentProfile]) -> List[int]:
    indices: List[int] = []
    last_index = -1
    for label in order:
        pick = _pick_index(label, profiles, after=last_index)
        if pick is None:
            pick = min(len(profiles) - 1, max(last_index + 1, 0))
        indices.append(pick)
        last_index = pick
    return indices


def _pick_index(label: str, profiles: Sequence[_SegmentProfile], *, after: int) -> Union[int, None]:
    best_idx: Union[int, None] = None
    best_score = -1.0
    for idx, profile in enumerate(profiles):
        if idx <= after:
            continue
        score = _score_label(label, profile)
        if score > best_score:
            best_score = score
            best_idx = idx
    return best_idx


def _score_label(label: str, profile: _SegmentProfile) -> float:
    target_position = {
        "setup": 0.05,
        "escalation": 0.25,
        "midpoint": 0.5,
        "crisis": 0.75,
        "payoff": 0.95,
    }[label]
    alignment = max(1.0 - abs(profile.position - target_position), 0.0)

    if label == "setup":
        raw = 0.6 * alignment + 0.4 * (1 - profile.conflict)
        penalty = max(profile.position - target_position, 0.0) * 0.7
    elif label == "escalation":
        raw = 0.55 * alignment + 0.25 * profile.tension + 0.2 * profile.conflict
        penalty = max(profile.position - target_position, 0.0) * 0.5
    elif label == "midpoint":
        raw = 0.45 * alignment + 0.35 * profile.twist + 0.2 * profile.tension
        penalty = abs(profile.position - target_position) * 0.15 + max(profile.conflict - 0.55, 0.0) * 0.4
    elif label == "crisis":
        raw = 0.4 * alignment + 0.35 * profile.conflict + 0.25 * profile.drop + 0.1 * profile.tension
        penalty = max(target_position - profile.position, 0.0) * 0.6
    else:  # payoff
        raw = 0.45 * alignment + 0.35 * profile.resolution + 0.2 * (1 - profile.conflict)
        penalty = max(target_position - profile.position, 0.0) * 0.7

    return _clamp(raw - penalty, 0.05, 1.0)


def _build_beat(beat_type: str, seg_index: int, segments: Sequence[Segment]) -> Beat:
    seg = segments[seg_index]
    note = _summarize(seg.text, max_len=140)
    return Beat(
        beat_type=beat_type,
        start_segment_index=seg_index,
        end_segment_index=seg_index,
        notes=note,
    )


def _summarize(text: str, *, max_len: int) -> str:
    condensed = " ".join(text.split())
    if len(condensed) <= max_len:
        return condensed
    return condensed[: max_len - 3] + "..."


def _keyword_score(text: str, keywords: Tuple[str, ...], *, weight: float, cap: float) -> float:
    hits = sum(text.count(keyword) for keyword in keywords)
    return min(hits * weight, cap)


def _get_value(raw: Any, key: str) -> Any:
    if isinstance(raw, dict):
        return raw.get(key)
    return getattr(raw, key, None)


def _clamp(value: float, lower: float, upper: float) -> float:
    if value < lower:
        return lower
    if value > upper:
        return upper
    return value


__all__ = ["Beat", "Segment", "extract_beats", "ALLOWED_TAXONOMY"]
