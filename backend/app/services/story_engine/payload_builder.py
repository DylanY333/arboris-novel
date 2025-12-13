from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional, Sequence

from ...schemas.rag import RagSearchHit
from ...schemas.story_engine import (
    ContextMergeSettings,
    MergedContext,
    StoryEngineCharacterStub,
    StoryEngineGenerationSettings,
    StoryEngineMeta,
    StoryEnginePayload,
    StoryEngineRagSnippet,
)
from ...schemas.worldbook import NovelMemoryBrief, WorldbookContextResponse, WorldbookEntityBrief
from .context_merge_service import MergeInput, merge_context


def build_story_engine_payload(
    *,
    project_id: str,
    novel_id: Optional[str],
    chapter_id: Optional[str],
    request_meta: Optional[Dict[str, Any]],
    world_context: WorldbookContextResponse,
    rag_hits: Optional[Sequence[RagSearchHit]],
    generation_settings: StoryEngineGenerationSettings,
    story_context: Optional[Dict[str, Any]] = None,
    merge_settings: Optional[ContextMergeSettings] = None,
) -> StoryEnginePayload:
    meta = _build_meta(project_id=project_id, novel_id=novel_id, chapter_id=chapter_id, request_meta=request_meta)
    character_team = _build_character_team(request_meta=request_meta, world_characters=world_context.characters)
    rag_snippets = _convert_rag_hits(rag_hits)
    merged_context_text = _build_legacy_merged_context(
        request_meta=request_meta,
        world_context=world_context,
    )
    merged_context = _build_structured_merged_context(
        characters=character_team,
        rag_snippets=rag_snippets,
        world_context=world_context,
        request_meta=request_meta,
        chapter_id=chapter_id,
        story_context=story_context,
        merge_settings=merge_settings,
    )

    return StoryEnginePayload(
        meta=meta,
        character_team=character_team,
        merged_context_text=merged_context_text,
        merged_context=merged_context,
        rag_snippets=rag_snippets,
        generation_settings=generation_settings,
    )


def _build_meta(
    *,
    project_id: str,
    novel_id: Optional[str],
    chapter_id: Optional[str],
    request_meta: Optional[Dict[str, Any]],
) -> StoryEngineMeta:
    meta_kwargs: Dict[str, Any] = {
        "project_id": project_id or "unknown",
        "novel_id": novel_id,
        "chapter_id": chapter_id,
    }
    if isinstance(request_meta, dict):
        for key in ("scene_id", "request_id", "trace_id", "character_id", "character_name"):
            if key in request_meta:
                meta_kwargs[key] = request_meta[key]
    return StoryEngineMeta(**meta_kwargs)


def _build_character_team(
    *,
    request_meta: Optional[Dict[str, Any]],
    world_characters: Sequence[WorldbookEntityBrief],
) -> List[StoryEngineCharacterStub]:
    stubs: List[StoryEngineCharacterStub] = []
    seen: set[str] = set()

    meta_characters = _extract_meta_characters(request_meta)
    for meta_char in meta_characters:
        stub = _coerce_character_stub(meta_char)
        if stub and stub.id not in seen:
            stubs.append(stub)
            seen.add(stub.id)

    for wb_char in world_characters:
        stub = _coerce_character_stub(wb_char)
        if stub and stub.id not in seen:
            stubs.append(stub)
            seen.add(stub.id)

    return stubs


def _coerce_character_stub(raw: Any) -> Optional[StoryEngineCharacterStub]:
    if isinstance(raw, StoryEngineCharacterStub):
        return raw

    if isinstance(raw, WorldbookEntityBrief):
        return StoryEngineCharacterStub(
            id=str(raw.id),
            name=raw.name,
            role=None,
            tags=raw.tags or None,
        )

    if isinstance(raw, dict):
        char_id = raw.get("id") or raw.get("character_id") or raw.get("profile_id")
        if not char_id:
            return None
        name = raw.get("name") or raw.get("character_name") or str(char_id)
        role = raw.get("role")
        tags = raw.get("tags") if isinstance(raw.get("tags"), list) else None
        importance = raw.get("importance") if isinstance(raw.get("importance"), (int, float)) else None
        return StoryEngineCharacterStub(
            id=str(char_id),
            name=str(name),
            role=role,
            tags=tags,
            importance=importance,
        )

    return None


def _extract_meta_characters(request_meta: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
    if not isinstance(request_meta, dict):
        return []

    characters = request_meta.get("characters")
    if isinstance(characters, list):
        return [c for c in characters if isinstance(c, dict)]

    if request_meta.get("character_id") or request_meta.get("character_context"):
        return [
            {
                "id": request_meta.get("character_id"),
                "name": request_meta.get("character_name"),
                "context": request_meta.get("character_context"),
            }
        ]

    return []


def _build_structured_merged_context(
    *,
    characters: List[StoryEngineCharacterStub],
    rag_snippets: List[StoryEngineRagSnippet],
    world_context: WorldbookContextResponse,
    request_meta: Optional[Dict[str, Any]],
    chapter_id: Optional[str],
    story_context: Optional[Dict[str, Any]],
    merge_settings: Optional[ContextMergeSettings],
) -> Optional[MergedContext]:
    inputs = MergeInput(
        characters=characters,
        character_profiles=None,
        worldbook_entities=_collect_worldbook_entities(world_context),
        story_context=_build_story_context(
            story_context=story_context,
            request_meta=request_meta,
            chapter_id=chapter_id,
        ),
        rag_snippets=rag_snippets,
        settings=merge_settings or ContextMergeSettings(),
    )
    return merge_context(inputs)


def _build_legacy_merged_context(
    *,
    request_meta: Optional[Dict[str, Any]],
    world_context: WorldbookContextResponse,
) -> str:
    segments: List[str] = []

    meta_context = _build_meta_context(request_meta)
    if meta_context:
        segments.append(meta_context)

    world_context_text = _format_worldbook_context(world_context)
    if world_context_text:
        segments.append(world_context_text)

    novel_memory_text = _format_novel_memory(world_context.novel_memory)
    if novel_memory_text:
        segments.append(novel_memory_text)

    merged = "\n\n".join(segment for segment in segments if segment).strip()
    return merged


def _build_meta_context(request_meta: Optional[Dict[str, Any]]) -> Optional[str]:
    if not isinstance(request_meta, dict):
        return None

    merged_context = request_meta.get("characters_merged_context")
    sections: List[str] = []
    if isinstance(merged_context, str) and merged_context.strip():
        sections.append(merged_context.strip())

    characters = _extract_meta_characters(request_meta)
    for char in characters:
        context_text = char.get("context") or char.get("context_text")
        if context_text:
            name = char.get("name") or char.get("id") or "角色"
            sections.append(f"[角色：{name}]\n{str(context_text).strip()}")

    single_context = request_meta.get("character_context")
    if isinstance(single_context, str) and single_context.strip():
        name = request_meta.get("character_name") or request_meta.get("character_id") or "角色"
        sections.append(f"[角色：{name}]\n{single_context.strip()}")

    if not sections:
        return None

    return "\n\n".join(sections)


def _format_worldbook_context(ctx: WorldbookContextResponse) -> Optional[str]:
    sections: List[str] = []

    world_entities_text = _format_entity_briefs("世界觀/勢力/地點", ctx.world_entities)
    if world_entities_text:
        sections.append(world_entities_text)

    character_entities_text = _format_entity_briefs("角色概述", ctx.characters)
    if character_entities_text:
        sections.append(character_entities_text)

    items_text = _format_entity_briefs("物品/神器", ctx.items)
    if items_text:
        sections.append(items_text)

    events_text = _format_entity_briefs("事件/傳說", ctx.events)
    if events_text:
        sections.append(events_text)

    if not sections:
        return None

    return "\n\n".join(sections)


def _format_entity_briefs(title: str, briefs: Iterable[WorldbookEntityBrief]) -> Optional[str]:
    items: List[str] = []
    for brief in briefs:
        parts: List[str] = [brief.name]
        if brief.summary:
            parts.append(brief.summary)
        if brief.tags:
            parts.append(f"tags: {', '.join(brief.tags)}")
        items.append(" - " + " | ".join(parts))

    if not items:
        return None

    return "\n".join([f"[{title}]", *items])


def _format_novel_memory(memory: Optional[NovelMemoryBrief]) -> Optional[str]:
    if memory is None:
        return None

    lines: List[str] = ["[小說記憶]"]
    if memory.character_states:
        lines.append("角色狀態:")
        for name, state in memory.character_states.items():
            lines.append(f" - {name}: {state}")
    if memory.open_loops:
        lines.append("未解開伏筆:")
        for loop in memory.open_loops:
            lines.append(f" - {loop}")
    if memory.resolved_loops:
        lines.append("已解伏筆:")
        for loop in memory.resolved_loops:
            lines.append(f" - {loop}")
    if memory.notes:
        lines.append(f"備註: {memory.notes}")

    return "\n".join(lines)


def _collect_worldbook_entities(ctx: WorldbookContextResponse) -> List[WorldbookEntityBrief]:
    entities: List[WorldbookEntityBrief] = []
    entities.extend(ctx.world_entities or [])
    entities.extend(ctx.characters or [])
    entities.extend(ctx.items or [])
    entities.extend(ctx.events or [])
    return entities


def _build_story_context(
    *,
    story_context: Optional[Dict[str, Any]],
    request_meta: Optional[Dict[str, Any]],
    chapter_id: Optional[str],
) -> Dict[str, Any]:
    result: Dict[str, Any] = {}
    if isinstance(story_context, dict):
        result.update(story_context)
    if isinstance(request_meta, dict):
        for key in ("chapter_title", "chapter_brief", "outline_node_id", "idea", "summary", "notes"):
            if key in request_meta and request_meta[key] is not None:
                result.setdefault(key, request_meta[key])
    if chapter_id:
        result.setdefault("chapter_id", chapter_id)
    return result


def _convert_rag_hits(rag_hits: Optional[Sequence[RagSearchHit]]) -> List[StoryEngineRagSnippet]:
    if not rag_hits:
        return []

    snippets: List[StoryEngineRagSnippet] = []
    for hit in rag_hits:
        if isinstance(hit, RagSearchHit):
            snippets.append(
                StoryEngineRagSnippet(
                    doc_id=hit.doc_id,
                    chunk_id=hit.chunk_id,
                    content=hit.content,
                    vector_score=hit.vector_score,
                    keyword_score=hit.keyword_score,
                    hybrid_score=hit.hybrid_score,
                    metadata=hit.metadata,
                )
            )
            continue

        if isinstance(hit, dict) and "doc_id" in hit and "content" in hit:
            snippets.append(
                StoryEngineRagSnippet(
                    doc_id=str(hit.get("doc_id")),
                    chunk_id=hit.get("chunk_id"),
                    content=str(hit.get("content") or ""),
                    vector_score=hit.get("vector_score"),
                    keyword_score=hit.get("keyword_score"),
                    hybrid_score=hit.get("hybrid_score"),
                    metadata=hit.get("metadata"),
                )
            )

    return snippets
