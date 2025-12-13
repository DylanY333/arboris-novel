from __future__ import annotations

from typing import Any, Dict, List, Optional, Sequence

from .scene_beat_extractor import Beat, extract_beats


def build_pattern_payload(
    *,
    segments: Sequence[Any],
    pattern_features: Optional[Sequence[Any]] = None,
    conflict_signals: Optional[Sequence[Any]] = None,
    scene_type: Optional[str] = None,
    base_payload: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Assemble pattern_payload while injecting deterministic beats.

    Existing fields are preserved; only the new `beats` key is added based on
    the provided segments to keep downstream consumers stable.
    """
    payload: Dict[str, Any] = dict(base_payload or {})
    payload["segments"] = list(segments)
    if pattern_features is not None:
        payload["pattern_features"] = list(pattern_features)
    if conflict_signals is not None:
        payload["conflict_signals"] = list(conflict_signals)
    if scene_type is not None:
        payload["scene_type"] = scene_type

    beats: List[Beat] = extract_beats(segments)
    payload["beats"] = [beat.to_dict() for beat in beats]
    return payload


__all__ = ["build_pattern_payload"]
