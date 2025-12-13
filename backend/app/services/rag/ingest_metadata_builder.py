from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Sequence, Union

from ...schemas.character_profile import CITAFItem, CITAFv2, CharacterProfile, CharacterStorySignals
from ...schemas.rag import RAGMetadata


def _normalize_metadata(metadata: Optional[Union[RAGMetadata, Dict[str, Any]]]) -> Dict[str, Any]:
    if metadata is None:
        return {}
    if isinstance(metadata, dict):
        return dict(metadata)
    if hasattr(metadata, "model_dump"):
        return metadata.model_dump(exclude_none=True)
    return dict(metadata)


def _merge_unique(*sources: Optional[Iterable[Any]]) -> List[str]:
    seen: set[str] = set()
    merged: List[str] = []
    for source in sources:
        if not source:
            continue
        for raw in source:
            value = str(raw).strip()
            if not value or value in seen:
                continue
            seen.add(value)
            merged.append(value)
    return merged


def _extract_character_ids(characters: Optional[Sequence[CharacterProfile]]) -> List[str]:
    ids: List[str] = []
    for character in characters or []:
        char_id = getattr(character, "id", None)
        if char_id is None:
            continue
        char_id_str = str(char_id).strip()
        if char_id_str:
            ids.append(char_id_str)
    return ids


def _collect_citaf_tags(citaf: Optional[CITAFv2]) -> List[str]:
    if citaf is None:
        return []

    tags: List[str] = []
    dimensions = [
        getattr(citaf, "contradictions", None),
        getattr(citaf, "instincts", None),
        getattr(citaf, "triggers", None),
        getattr(citaf, "aspirations", None),
        getattr(citaf, "fears", None),
    ]
    for dim in dimensions:
        for item in dim or []:
            if isinstance(item, CITAFItem):
                tags.extend([t for t in item.tags or [] if t])
                if item.label:
                    tags.append(item.label)
            elif isinstance(item, str):
                if item:
                    tags.append(item)
            elif isinstance(item, dict):
                label = item.get("label")
                if label:
                    tags.append(str(label))
                for t in item.get("tags") or []:
                    if t:
                        tags.append(str(t))
    return _merge_unique(tags)


def _collect_story_signals(signals: Optional[CharacterStorySignals]) -> List[str]:
    if signals is None:
        return []

    collected: List[str] = []
    bool_flags = {
        "is_protagonist": "protagonist",
        "is_antagonist": "antagonist",
        "is_love_interest": "love_interest",
    }
    for field, label in bool_flags.items():
        if getattr(signals, field, False):
            collected.append(label)

    numeric_fields = ("importance_level", "pov_weight", "screen_time_level")
    for field in numeric_fields:
        value = getattr(signals, field, None)
        if value is not None:
            collected.append(f"{field}:{value}")

    return _merge_unique(collected)


def _collect_character_tags(characters: Optional[Sequence[CharacterProfile]]) -> Dict[str, List[str]]:
    character_ids = _extract_character_ids(characters)
    citaf_tags: List[str] = []
    story_signals: List[str] = []
    for character in characters or []:
        citaf_tags.extend(_collect_citaf_tags(getattr(character, "citaf", None)))
        story_signals.extend(_collect_story_signals(getattr(character, "story_signals", None)))

    return {
        "character_ids": _merge_unique(character_ids),
        "citaf_tags": _merge_unique(citaf_tags),
        "story_signals": _merge_unique(story_signals),
    }


def build_ingest_metadata(
    metadata: Optional[Union[RAGMetadata, Dict[str, Any]]],
    *,
    characters: Optional[Sequence[CharacterProfile]] = None,
) -> Dict[str, Any]:
    """
    Build ingestable metadata dict while injecting character signals without altering existing fields.
    """
    normalized = _normalize_metadata(metadata)
    character_fields = _collect_character_tags(characters)

    normalized["character_ids"] = _merge_unique(normalized.get("character_ids"), character_fields["character_ids"])
    normalized["citaf_tags"] = _merge_unique(normalized.get("citaf_tags"), character_fields["citaf_tags"])
    normalized["story_signals"] = _merge_unique(normalized.get("story_signals"), character_fields["story_signals"])

    return normalized


__all__ = ["build_ingest_metadata"]
