from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Sequence, Tuple

from sqlalchemy.ext.asyncio import AsyncSession

from ...core.config import settings
from ...schemas.rag import RAGSearchRequest, RagSearchHit
from ...schemas.story_engine import (
    CharacterContextBlock,
    ContextInspectorRequest,
    ContextInspectorResponse,
    ContextMergeSettings,
    MergedContext,
    RagContextBlock,
    StoryContextBlock,
    StoryEngineGenerationSettings,
    StoryEngineRagSnippet,
    WorldbookContextBlock,
)
from ...schemas.worldbook import WorldbookContextResponse
from ...services.story_engine import build_story_engine_payload
from ..story_rag_service import get_default_story_rag_service
from ..worldbook_service import WorldbookService

logger = logging.getLogger(__name__)


class ContextInspectorService:
    """Build and expose StoryEngine merged context for inspection."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.worldbook_service = WorldbookService(session)
        self.story_rag_service = get_default_story_rag_service()

    async def inspect_by_chapter(self, payload: ContextInspectorRequest) -> ContextInspectorResponse:
        world_context_raw = await self.worldbook_service.get_context(
            project_id=payload.project_id, novel_id=payload.novel_id, chapter_id=payload.chapter_id
        )
        world_context = WorldbookContextResponse.model_validate(world_context_raw)
        rag_hits, rag_snippets = await self._resolve_rag_inputs(payload)
        merge_settings = payload.merge_settings or ContextMergeSettings(rag_top_n=payload.rag_top_k or 5)
        generation_settings = self._resolve_generation_settings(payload.generation_settings)
        story_context = self._build_story_context(
            payload=payload,
            world_context=world_context,
            mode="chapter",
        )
        payload_v2 = build_story_engine_payload(
            project_id=payload.project_id,
            novel_id=payload.novel_id,
            chapter_id=payload.chapter_id,
            request_meta=payload.meta,
            world_context=world_context,
            rag_hits=rag_hits,
            generation_settings=generation_settings,
            story_context=story_context,
            merge_settings=merge_settings,
        )
        rag_snippets_final = rag_snippets or payload_v2.rag_snippets
        return self.build_response(
            merged_context=payload_v2.merged_context,
            merged_context_text=payload_v2.merged_context_text,
            rag_snippets=rag_snippets_final,
        )

    async def inspect_by_raw_context(self, payload: ContextInspectorRequest) -> ContextInspectorResponse:
        if payload.merged_context:
            return self.build_response(
                merged_context=payload.merged_context,
                merged_context_text=payload.merged_context_text,
                rag_snippets=self._coerce_rag_snippets(payload.rag_snippets),
            )

        world_context = await self._resolve_world_context(payload)
        rag_hits, rag_snippets = await self._resolve_rag_inputs(payload)
        merge_settings = payload.merge_settings or ContextMergeSettings(rag_top_n=payload.rag_top_k or 5)
        generation_settings = self._resolve_generation_settings(payload.generation_settings)
        story_context = self._build_story_context(
            payload=payload,
            world_context=world_context,
            mode="raw",
        )
        payload_v2 = build_story_engine_payload(
            project_id=payload.project_id,
            novel_id=payload.novel_id,
            chapter_id=payload.chapter_id,
            request_meta=payload.meta,
            world_context=world_context,
            rag_hits=rag_hits,
            generation_settings=generation_settings,
            story_context=story_context,
            merge_settings=merge_settings,
        )
        rag_snippets_final = rag_snippets or payload_v2.rag_snippets
        merged_context_text = payload.merged_context_text or payload_v2.merged_context_text
        return self.build_response(
            merged_context=payload_v2.merged_context,
            merged_context_text=merged_context_text,
            rag_snippets=rag_snippets_final,
        )

    def build_response(
        self,
        *,
        merged_context: Optional[MergedContext],
        merged_context_text: Optional[str],
        rag_snippets: Optional[Sequence[StoryEngineRagSnippet]],
    ) -> ContextInspectorResponse:
        characters: List[CharacterContextBlock] = merged_context.characters if merged_context else []
        worldbook_blocks: List[WorldbookContextBlock] = merged_context.worldbook if merged_context else []
        story_block: Optional[StoryContextBlock] = merged_context.story if merged_context else None
        rag_blocks: List[RagContextBlock] = merged_context.rag if merged_context else []
        meta_payload: Dict[str, Any] = merged_context.meta if merged_context and merged_context.meta else {}

        return ContextInspectorResponse(
            merged_context=merged_context,
            merged_context_text=merged_context_text,
            characters=characters,
            worldbook=worldbook_blocks,
            story=story_block,
            rag=rag_blocks,
            rag_snippets=list(rag_snippets) if rag_snippets else [],
            meta=meta_payload,
        )

    async def _resolve_rag_inputs(
        self, payload: ContextInspectorRequest
    ) -> Tuple[Optional[List[RagSearchHit]], List[StoryEngineRagSnippet]]:
        if payload.rag_hits:
            hits = [RagSearchHit.model_validate(hit) for hit in payload.rag_hits]
            return hits, self._convert_hits_to_snippets(hits)

        if payload.rag_snippets:
            snippets = self._coerce_rag_snippets(payload.rag_snippets)
            hits = [self._snippet_to_hit(snippet) for snippet in snippets]
            return hits, snippets

        if payload.use_rag and payload.chapter_brief:
            hits = await self._search_rag(
                query=payload.chapter_brief,
                project_id=payload.project_id,
                top_k=payload.rag_top_k,
            )
            return hits, self._convert_hits_to_snippets(hits or [])

        return None, []

    async def _search_rag(self, query: str, project_id: str, top_k: int) -> Optional[List[RagSearchHit]]:
        if not query:
            return None
        try:
            response = await self.story_rag_service.rag_engine.search(
                RAGSearchRequest(query=query, project_id=project_id, top_k=top_k or 5)
            )
        except Exception as exc:  # pragma: no cover - defensive
            logger.warning("ContextInspector RAG search failed: %s", exc)
            return None

        hits: List[RagSearchHit] = []
        for hit in response.hits:
            metadata: Dict[str, Any]
            if hasattr(hit, "metadata") and hasattr(hit.metadata, "model_dump"):
                metadata = hit.metadata.model_dump()
            else:
                metadata = getattr(hit, "metadata", {}) or {}

            hits.append(
                RagSearchHit(
                    doc_id=str(getattr(hit, "document_id", None) or getattr(hit, "id", "unknown")),
                    chunk_id=str(getattr(hit, "chunk_id", "")) or None,
                    content=getattr(hit, "text", "") or "",
                    vector_score=getattr(hit, "vector_score", None),
                    keyword_score=getattr(hit, "keyword_score", None),
                    hybrid_score=getattr(hit, "score", None),
                    metadata=metadata or None,
                )
            )
        return hits

    def _convert_hits_to_snippets(self, hits: Sequence[RagSearchHit]) -> List[StoryEngineRagSnippet]:
        snippets: List[StoryEngineRagSnippet] = []
        for hit in hits:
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
        return snippets

    def _snippet_to_hit(self, snippet: StoryEngineRagSnippet) -> RagSearchHit:
        return RagSearchHit(
            doc_id=snippet.doc_id,
            chunk_id=snippet.chunk_id,
            content=snippet.content,
            vector_score=snippet.vector_score,
            keyword_score=snippet.keyword_score,
            hybrid_score=snippet.hybrid_score,
            metadata=snippet.metadata,
        )

    async def _resolve_world_context(self, payload: ContextInspectorRequest) -> WorldbookContextResponse:
        if payload.world_context:
            return WorldbookContextResponse.model_validate(payload.world_context)
        world_context_raw = await self.worldbook_service.get_context(
            project_id=payload.project_id, novel_id=payload.novel_id, chapter_id=payload.chapter_id
        )
        return WorldbookContextResponse.model_validate(world_context_raw)

    def _build_story_context(
        self, *, payload: ContextInspectorRequest, world_context: WorldbookContextResponse, mode: str
    ) -> Dict[str, Any]:
        story_context: Dict[str, Any] = {
            "mode": mode,
            "chapter_brief": payload.chapter_brief,
            "outline_node_id": payload.outline_node_id,
            "target_lang": payload.target_lang,
            "chapter_id": payload.chapter_id,
            "meta": payload.meta or {},
        }
        if world_context.novel_memory:
            story_context["novel_memory"] = world_context.novel_memory.model_dump()
        return story_context

    def _coerce_rag_snippets(self, snippets: Optional[Sequence[StoryEngineRagSnippet]]) -> List[StoryEngineRagSnippet]:
        return [StoryEngineRagSnippet.model_validate(snippet) for snippet in snippets or []]

    def _resolve_generation_settings(
        self, overrides: Optional[StoryEngineGenerationSettings]
    ) -> StoryEngineGenerationSettings:
        base = StoryEngineGenerationSettings(
            model=settings.story_engine_model,
            temperature=settings.story_engine_temperature,
            top_p=0.9,
            max_tokens=settings.story_engine_max_tokens,
        )
        if overrides is None:
            return base
        merged = {
            **base.model_dump(),
            **overrides.model_dump(exclude_none=True, exclude_unset=True),
        }
        return StoryEngineGenerationSettings(**merged)
