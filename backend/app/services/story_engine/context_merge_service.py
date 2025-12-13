from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Sequence

from ...schemas.character import CharacterProfile
from ...schemas.character_patch import CITAFSignals
from ...schemas.story_engine import (
    CharacterContextBlock,
    ContextMergeSettings,
    MergedContext,
    RagContextBlock,
    StoryContextBlock,
    StoryEngineCharacterStub,
    StoryEngineRagSnippet,
    WorldbookContextBlock,
)
from ...schemas.worldbook import WorldbookEntityBrief


@dataclass
class MergeInput:
    characters: Sequence[StoryEngineCharacterStub]
    character_profiles: Optional[Sequence[CharacterProfile]] = None
    worldbook_entities: Optional[Sequence[WorldbookEntityBrief]] = None
    story_context: Optional[Dict[str, Any]] = None
    rag_snippets: Optional[Sequence[StoryEngineRagSnippet]] = None
    settings: Optional[ContextMergeSettings] = None


def merge_context(inputs: MergeInput) -> MergedContext:
    settings = inputs.settings or ContextMergeSettings()
    character_blocks = _merge_characters(inputs.characters, inputs.character_profiles, settings)
    worldbook_blocks = _merge_worldbook_entities(inputs.worldbook_entities, settings)
    story_block = _merge_story_context(inputs.story_context)
    rag_blocks = _merge_rag_snippets(inputs.rag_snippets, settings)

    meta: Dict[str, Any] = {
        "strategy_version": settings.strategy_version,
        "rag_top_n": settings.rag_top_n,
        "max_characters": settings.max_characters,
        "max_worldbook_entities": settings.max_worldbook_entities,
        "group_worldbook_by_type": True,
    }

    return MergedContext(
        characters=character_blocks,
        worldbook=worldbook_blocks,
        story=story_block,
        rag=rag_blocks,
        meta=meta,
    )


def _merge_characters(
    characters: Sequence[StoryEngineCharacterStub],
    profiles: Optional[Sequence[CharacterProfile]],
    settings: ContextMergeSettings,
) -> List[CharacterContextBlock]:
    blocks: List[CharacterContextBlock] = []
    profile_map: Dict[str, CharacterProfile] = {
        str(profile.id): profile for profile in profiles or [] if getattr(profile, "id", None)
    }
    for idx, char in enumerate(characters or []):
        profile = profile_map.get(str(char.id))
        citaf_signals = _extract_citaf_signals(profile)
        profile_summary = _build_profile_summary(profile, citaf_signals)
        importance = getattr(char, "importance", None)
        blocks.append(
            CharacterContextBlock(
                id=str(char.id),
                name=char.name,
                role=char.role,
                tags=char.tags,
                importance=importance,
                profile_summary=profile_summary,
                citaf_signals=citaf_signals,
            )
        )

    def _importance_key(block: CharacterContextBlock, index: int) -> float:
        if block.importance is None:
            return -index
        return float(block.importance)

    indexed_blocks = list(enumerate(blocks))
    indexed_blocks.sort(key=lambda item: _importance_key(item[1], item[0]), reverse=True)
    sorted_blocks = [item[1] for item in indexed_blocks]

    if settings.max_characters and settings.max_characters > 0:
        sorted_blocks = sorted_blocks[: settings.max_characters]

    return sorted_blocks


def _merge_worldbook_entities(
    entities: Optional[Sequence[WorldbookEntityBrief]],
    settings: ContextMergeSettings,
) -> List[WorldbookContextBlock]:
    if not entities:
        return []

    blocks: List[WorldbookContextBlock] = [
        WorldbookContextBlock(
            id=str(entity.id),
            name=entity.name,
            entity_type=entity.type,
            summary=entity.summary,
            tags=entity.tags or None,
        )
        for entity in entities
    ]

    if settings.max_worldbook_entities and settings.max_worldbook_entities > 0:
        blocks = blocks[: settings.max_worldbook_entities]

    blocks.sort(key=lambda block: (block.entity_type or "", block.name))
    return blocks


def _merge_story_context(story_context: Optional[Dict[str, Any]]) -> Optional[StoryContextBlock]:
    if not isinstance(story_context, dict):
        return None

    summary = _safe_str(
        story_context.get("summary")
        or story_context.get("chapter_brief")
        or story_context.get("idea")
        or story_context.get("outline_summary")
    )
    title = _safe_str(story_context.get("title") or story_context.get("chapter_title"))
    notes = _safe_str(story_context.get("notes"))
    meta = {
        key: value
        for key, value in story_context.items()
        if key
        not in {
            "summary",
            "chapter_brief",
            "idea",
            "outline_summary",
            "title",
            "chapter_title",
            "notes",
            "chapter_id",
            "outline_node_id",
        }
    }
    if not any([summary, title, notes, meta, story_context.get("chapter_id"), story_context.get("outline_node_id")]):
        return None

    meta_payload = meta or None
    return StoryContextBlock(
        chapter_id=_safe_str(story_context.get("chapter_id")),
        outline_node_id=_safe_str(story_context.get("outline_node_id")),
        title=title,
        summary=summary,
        notes=notes,
        meta=meta_payload,
    )


def _merge_rag_snippets(
    rag_snippets: Optional[Sequence[StoryEngineRagSnippet]],
    settings: ContextMergeSettings,
) -> List[RagContextBlock]:
    if not rag_snippets:
        return []

    def _score(snippet: StoryEngineRagSnippet) -> float:
        if snippet.hybrid_score is not None:
            return float(snippet.hybrid_score)
        if snippet.vector_score is not None:
            return float(snippet.vector_score)
        if snippet.keyword_score is not None:
            return float(snippet.keyword_score)
        return 0.0

    sorted_snippets = sorted(rag_snippets, key=_score, reverse=True)
    top_n = settings.rag_top_n if settings.rag_top_n and settings.rag_top_n > 0 else len(sorted_snippets)
    limited_snippets = sorted_snippets[:top_n]

    blocks: List[RagContextBlock] = []
    for snippet in limited_snippets:
        metadata = snippet.metadata if isinstance(snippet.metadata, dict) else None
        blocks.append(
            RagContextBlock(
                doc_id=snippet.doc_id,
                chunk_id=snippet.chunk_id,
                content=snippet.content,
                vector_score=snippet.vector_score,
                keyword_score=snippet.keyword_score,
                hybrid_score=snippet.hybrid_score,
                metadata=metadata.copy() if metadata else None,
            )
        )
    return blocks


def _extract_citaf_signals(profile: Optional[CharacterProfile]) -> Optional[Dict[str, List[str]]]:
    if profile is None:
        return None
    citaf: Optional[CITAFSignals] = getattr(profile, "citaf", None)
    if citaf is None:
        return None
    signals = {
        "contradictions": citaf.contradictions,
        "instincts": citaf.instincts,
        "triggers": citaf.triggers,
        "aspirations": citaf.aspirations,
        "fears": citaf.fears,
    }
    has_value = any(signals.values())
    return signals if has_value else None


def _build_profile_summary(
    profile: Optional[CharacterProfile],
    citaf_signals: Optional[Dict[str, List[str]]],
) -> Optional[str]:
    if profile is None:
        return None

    parts: List[str] = []
    if profile.identity_core:
        parts.append(f"identity: {', '.join(profile.identity_core.keys())}")
    if profile.psychology:
        parts.append(f"psychology: {', '.join(profile.psychology.keys())}")
    if profile.voice:
        parts.append(f"voice: {', '.join(profile.voice.keys())}")
    if profile.tags:
        parts.append(f"tags: {', '.join(profile.tags)}")
    if citaf_signals:
        highlights = [f"{key}={len(val)}" for key, val in citaf_signals.items() if val]
        if highlights:
            parts.append("citaf: " + "; ".join(highlights))

    if not parts:
        return None
    return " | ".join(parts)


def _safe_str(value: Any) -> Optional[str]:
    if value is None:
        return None
    value_str = str(value).strip()
    return value_str or None
