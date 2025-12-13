from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ...schemas.rag import RAGSearchRequest, RAGChunk
from ...schemas.rag_author import (
    AuthorRagHit,
    AuthorRagPatternGroup,
    AuthorSceneRagResult,
    AuthorSceneRequest,
)
from ..rag_engine_service import RagEngineService, get_default_rag_engine

logger = logging.getLogger(__name__)


class AuthorRagOrchestratorService:
    """
    Author-facing scene orchestrator: plans a few retrieval passes and merges results.
    Lives above RagEngineService and only relies on hybrid search primitives.
    """

    def __init__(self, rag_engine: Optional[RagEngineService] = None) -> None:
        self.rag_engine = rag_engine or get_default_rag_engine()

    async def run_scene(self, payload: AuthorSceneRequest) -> AuthorSceneRagResult:
        query_plan = self._build_query_plan(payload)
        merged_hits = await self._execute_plan(query_plan, payload)
        sorted_hits = sorted(merged_hits, key=lambda h: (h.hybrid_score or 0.0), reverse=True)
        trimmed_hits = sorted_hits[: max(payload.max_results, 0)]
        groups = self._build_groups(trimmed_hits, query_plan)

        return AuthorSceneRagResult(
            project_id=payload.project_id,
            novel_id=payload.novel_id,
            chapter_id=payload.chapter_id,
            scene_type=payload.scene_type,
            query_plan=query_plan,
            raw_hits=trimmed_hits,
            groups=groups,
        )

    def _build_query_plan(self, payload: AuthorSceneRequest) -> List[Dict[str, Any]]:
        """
        Build 2–3 light-weight queries that highlight scene intent, characters, and world tags.
        """
        base_brief = (payload.outline_node_brief or "").strip()
        character_hint = ", ".join(payload.focus_characters) if payload.focus_characters else ""
        tag_hint = ", ".join(payload.world_tags) if payload.world_tags else ""
        tone_hint = payload.tone or ""
        stakes_hint = f"stakes level {payload.stakes_level}" if payload.stakes_level else ""
        scene_label = payload.scene_type or "scene beat"

        # Primary: literal beat with optional tone + stakes.
        main_query_parts = [scene_label, tone_hint, stakes_hint, base_brief]
        if character_hint:
            main_query_parts.append(f"characters: {character_hint}")
        if tag_hint:
            main_query_parts.append(f"world: {tag_hint}")
        primary_query = " | ".join([p for p in main_query_parts if p])

        plan: List[Dict[str, Any]] = []
        if primary_query:
            plan.append(
                {
                    "label": "scene_pulse",
                    "query": primary_query,
                    "top_k": payload.per_query_top_k,
                    "focus": {"scene_type": payload.scene_type, "tone": tone_hint or None, "stakes": payload.stakes_level},
                }
            )

        # Secondary: character conflict/chemistry query.
        if payload.focus_characters:
            character_query = " ".join(
                ["/".join(payload.focus_characters), tone_hint, "conflict" if payload.stakes_level and payload.stakes_level >= 3 else "bond", base_brief]
            ).strip()
            plan.append(
                {
                    "label": "character_focus",
                    "query": character_query or primary_query or scene_label,
                    "top_k": payload.per_query_top_k,
                    "focus": {"characters": payload.focus_characters, "stakes": payload.stakes_level},
                }
            )

        # Tertiary: world/tag driven flavor query.
        if tag_hint:
            world_query = " ".join([tag_hint, tone_hint, scene_label, "world detail", base_brief]).strip()
            plan.append(
                {
                    "label": "world_flavor",
                    "query": world_query or primary_query or tag_hint,
                    "top_k": max(8, payload.per_query_top_k // 2),
                    "focus": {"tags": payload.world_tags},
                }
            )

        # If nothing was produced (empty brief), still return a fallback.
        if not plan:
            plan.append(
                {
                    "label": "fallback",
                    "query": scene_label,
                    "top_k": payload.per_query_top_k,
                    "focus": {},
                }
            )
        return plan

    async def _execute_plan(self, plan: Sequence[Dict[str, Any]], payload: AuthorSceneRequest) -> List[AuthorRagHit]:
        merged: Dict[Tuple[str, str], AuthorRagHit] = {}
        for step in plan:
            query_text = (step.get("query") or "").strip()
            if not query_text:
                continue
            try:
                response = await self.rag_engine.search(
                    RAGSearchRequest(
                        query=query_text,
                        project_id=payload.project_id,
                        novel_id=payload.novel_id,
                        top_k=int(step.get("top_k") or payload.per_query_top_k),
                        min_score=payload.min_score,
                        keyword=query_text,
                    )
                )
                step_hits = self._to_author_hits(response.hits, source_label=step.get("label"))
            except Exception as exc:  # pragma: no cover - defensive fallback
                logger.warning("AuthorRag orchestrator search failed for query '%s': %s", query_text, exc)
                continue

            for hit in step_hits:
                dedup_key = (hit.doc_id, hit.chunk_id or "")
                existing = merged.get(dedup_key)
                if existing is None or (hit.hybrid_score or 0.0) > (existing.hybrid_score or 0.0):
                    merged[dedup_key] = hit
        return list(merged.values())

    def _to_author_hits(self, hits: Sequence[RAGChunk], source_label: Optional[str]) -> List[AuthorRagHit]:
        results: List[AuthorRagHit] = []
        for hit in hits:
            doc_id = str(getattr(hit, "document_id", None) or getattr(hit, "id", "unknown"))
            chunk_id_raw = getattr(hit, "chunk_id", None)
            chunk_id = str(chunk_id_raw) if chunk_id_raw is not None else None

            chunk_index: Optional[int]
            try:
                chunk_index = int(chunk_id_raw) if chunk_id_raw is not None else getattr(hit, "chunk_index", None)
            except (TypeError, ValueError):
                chunk_index = getattr(hit, "chunk_index", None)

            metadata: Optional[Dict[str, Any]]
            metadata_field = getattr(hit, "metadata", None)
            if metadata_field is None:
                metadata = None
            elif hasattr(metadata_field, "model_dump"):
                metadata = metadata_field.model_dump()
            else:
                metadata = dict(metadata_field) if isinstance(metadata_field, dict) else None

            hybrid_score = getattr(hit, "hybrid_score", None)
            if hybrid_score is None:
                hybrid_score = getattr(hit, "score", None)

            results.append(
                AuthorRagHit(
                    doc_id=doc_id,
                    chunk_id=chunk_id,
                    chunk_index=chunk_index,
                    content=getattr(hit, "text", "") or "",
                    vector_score=getattr(hit, "vector_score", None),
                    keyword_score=getattr(hit, "keyword_score", None),
                    hybrid_score=hybrid_score,
                    rerank_score=None,
                    source_query_label=source_label,
                    metadata=metadata,
                )
            )
        return results

    def _build_groups(self, hits: List[AuthorRagHit], plan: Sequence[Dict[str, Any]]) -> List[AuthorRagPatternGroup]:
        if not hits:
            return []

        groups: List[AuthorRagPatternGroup] = []
        primary_label = plan[0].get("label") if plan else "scene_pulse"
        primary_hits = [h for h in hits if h.source_query_label == primary_label] or hits[:4]
        groups.append(
            AuthorRagPatternGroup(
                id="mainstream",
                label="Mainstream pattern",
                description="Direct matches for the current beat and tone.",
                hits=primary_hits[:6],
                suggested_usage="Anchor the scene with these snippets; keep stakes and pacing consistent.",
            )
        )

        # Alternative twist: hits coming from non-primary queries or with distinct metadata tags.
        alternative_candidates = [h for h in hits if h not in primary_hits]
        if alternative_candidates:
            alternative_hits = self._prioritize_by_tags(alternative_candidates)
            groups.append(
                AuthorRagPatternGroup(
                    id="alternative",
                    label="Alternative/twist",
                    description="Off-beat angles from character chemistry or world flavor.",
                    hits=alternative_hits[:6],
                    suggested_usage="Use sparingly to inject surprises or secondary motifs.",
                )
            )

        # Character lens: favor hits that mention characters or come from the character-focused query.
        character_hits = [h for h in hits if h.source_query_label == "character_focus"]
        if character_hits and len(groups) < 3:
            groups.append(
                AuthorRagPatternGroup(
                    id="character_focus",
                    label="Character lens",
                    description="Moments tied to the cast’s dynamics.",
                    hits=character_hits[:6],
                    suggested_usage="Blend with mainline beats to keep POV and relationships vivid.",
                )
            )
        return groups

    def _prioritize_by_tags(self, hits: List[AuthorRagHit]) -> List[AuthorRagHit]:
        """Prefer hits that carry metadata tags to diversify flavors."""
        scored: List[Tuple[float, AuthorRagHit]] = []
        for h in hits:
            tag_count = 0
            if h.metadata:
                tags = h.metadata.get("tags") or []
                if isinstance(tags, list):
                    tag_count = len(tags)
            score = (h.hybrid_score or 0.0) + 0.01 * tag_count
            scored.append((score, h))
        scored.sort(key=lambda pair: pair[0], reverse=True)
        return [h for _, h in scored]
