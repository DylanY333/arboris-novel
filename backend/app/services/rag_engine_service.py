from __future__ import annotations

from typing import List, Any, Optional, Sequence
import logging
from uuid import uuid4
from sqlalchemy.ext.asyncio import AsyncSession
import time

from ..schemas.rag import RAGMetadata, RAGSearchRequest, RagMatchedTerm, RagScoreBreakdown, RagSearchDebug
from ..schemas.rag_unified import RAGHitUnified, RAGScoreUnified, RAGSearchResponseUnified
from .embedding_service import EmbeddingService, get_default_embedding_service
from .vector_store_service import (
    DEFAULT_PROJECT_ID,
    RagSearchHit as VectorSearchHit,
    RagStoredChunk,
    VectorStoreService,
)

logger = logging.getLogger(__name__)
HYBRID_ALPHA = 0.85
HYBRID_BETA = 0.15


class RagEngineService:
    """RAG v2 引擎：封裝 query embedding、向量檢索與結果格式化。"""

    def __init__(
        self,
        session: Optional[AsyncSession] = None,
        embedding_service: Optional[EmbeddingService] = None,
        vector_store: Optional[VectorStoreService] = None,
        hybrid_alpha: float = HYBRID_ALPHA,
        hybrid_beta: Optional[float] = None,
    ) -> None:
        self.session = session
        self.embedding_service = embedding_service or get_default_embedding_service()
        self.vector_store = vector_store or VectorStoreService()
        self.hybrid_alpha = hybrid_alpha
        self.hybrid_beta = hybrid_beta if hybrid_beta is not None else max(0.0, 1.0 - hybrid_alpha)

    async def search(self, payload: RAGSearchRequest) -> RAGSearchResponseUnified:
        query = (payload.query or "").strip()
        page = max(getattr(payload, "page", None) or 1, 1)
        page_size = max(getattr(payload, "page_size", None) or payload.top_k or 10, 1)
        if not query:
            return RAGSearchResponseUnified(
                hits=[],
                page=page,
                page_size=page_size,
                total=0,
                has_more=False,
                query=query or None,
                debug={"reason": "empty_query"},
            )

        project_id = payload.project_id or DEFAULT_PROJECT_ID
        keyword = payload.keyword or query
        query_embedding = await self.embedding_service.embed_text(query)
        worldbook_filters = (
            payload.worldbook_filters.model_dump(exclude_none=True) if payload.worldbook_filters else None
        )
        worldbook_hints = payload.worldbook_hints.model_dump(exclude_none=True) if payload.worldbook_hints else None
        search_result = await self.vector_store.search_rag(
            query_embedding=query_embedding,
            project_id=project_id,
            novel_id=payload.novel_id,
            top_k=page * page_size,
            min_score=payload.min_score,
            keyword=keyword,
            return_total=True,
            worldbook_filters=worldbook_filters,
            worldbook_hints=worldbook_hints,
        )
        hits, total_hits = search_result if isinstance(search_result, tuple) else (search_result, len(search_result))
        start = (page - 1) * page_size
        end = start + page_size
        paginated_hits = hits[start:end]
        formatted = [self._to_unified_hit(hit) for hit in paginated_hits]
        has_more = page * page_size < total_hits
        debug = {
            "backend": "sqlite",
            "query": query,
            "top_k": page_size,
            "hit_count": len(formatted),
            "project_id": project_id,
            "novel_id": payload.novel_id,
        }
        return RAGSearchResponseUnified(
            hits=formatted,
            page=page,
            page_size=page_size,
            total=total_hits,
            has_more=has_more,
            query=query,
            debug=debug,
        )

    async def search_debug(self, payload: RAGSearchRequest) -> RAGSearchResponseUnified:
        query = (payload.query or "").strip()
        project_id = payload.project_id or DEFAULT_PROJECT_ID
        page = max(getattr(payload, "page", None) or 1, 1)
        page_size = max(getattr(payload, "page_size", None) or payload.top_k or 10, 1)
        keyword = payload.keyword or query
        query_terms = self._tokenize(keyword)
        if not query:
            debug_info = RagSearchDebug(
                backend="sqlite",
                query=query,
                top_k=page_size,
                hit_count=0,
                elapsed_ms=0.0,
                alpha=self.hybrid_alpha,
                beta=self.hybrid_beta,
                query_terms=query_terms or None,
            ).model_dump(exclude_none=True)
            debug_info.update({"project_id": project_id, "novel_id": payload.novel_id, "reason": "empty_query"})
            return RAGSearchResponseUnified(
                hits=[],
                page=page,
                page_size=page_size,
                total=0,
                has_more=False,
                query=query or None,
                debug=debug_info,
        )

        start = time.perf_counter()
        query_embedding = await self.embedding_service.embed_text(query)
        worldbook_filters = (
            payload.worldbook_filters.model_dump(exclude_none=True) if payload.worldbook_filters else None
        )
        worldbook_hints = payload.worldbook_hints.model_dump(exclude_none=True) if payload.worldbook_hints else None
        search_result = await self.vector_store.search_rag(
            query_embedding=query_embedding,
            project_id=project_id,
            novel_id=payload.novel_id,
            top_k=page * page_size,
            min_score=payload.min_score,
            keyword=keyword,
            return_total=True,
            worldbook_filters=worldbook_filters,
            worldbook_hints=worldbook_hints,
        )
        elapsed_ms = (time.perf_counter() - start) * 1000
        hits, total_hits = search_result if isinstance(search_result, tuple) else (search_result, len(search_result))
        start_idx = (page - 1) * page_size
        end_idx = start_idx + page_size
        paginated_hits = hits[start_idx:end_idx]

        formatted_hits = [
            self._to_unified_hit(hit, query_terms=query_terms, rank=start_idx + idx + 1, include_breakdown=True)
            for idx, hit in enumerate(paginated_hits)
        ]
        has_more = page * page_size < total_hits
        debug_obj = RagSearchDebug(
            backend="sqlite",
            query=query,
            top_k=page_size,
            hit_count=len(formatted_hits),
            elapsed_ms=round(elapsed_ms, 4),
            alpha=self.hybrid_alpha,
            beta=self.hybrid_beta,
            query_terms=query_terms or None,
        )
        debug_info = debug_obj.model_dump(exclude_none=True)
        debug_info.update({"project_id": project_id, "novel_id": payload.novel_id})

        return RAGSearchResponseUnified(
            hits=formatted_hits,
            page=page,
            page_size=page_size,
            total=total_hits,
            has_more=has_more,
            query=query,
            debug=debug_info,
        )

    def _to_unified_hit(
        self,
        hit: VectorSearchHit,
        *,
        rank: Optional[int] = None,
        include_breakdown: bool = False,
        query_terms: Optional[Sequence[str]] = None,
    ) -> RAGHitUnified:
        metadata_dict = hit.metadata or {}
        merged_tags = sorted(
            {
                *self._coerce_str_list(metadata_dict.get("tags")),
                *self._coerce_str_list(metadata_dict.get("worldbook_tags")),
            }
        )
        relations = self._coerce_relations(
            metadata_dict.get("worldbook_relations") or metadata_dict.get("relations")
        )
        relation_types = self._coerce_str_list(
            metadata_dict.get("worldbook_relation_types") or metadata_dict.get("relation_types")
        )
        if not relation_types and relations:
            relation_types = self._derive_relation_types(relations)
        entity_signals = self._coerce_entity_signals(
            metadata_dict.get("worldbook_entity_signals") or metadata_dict.get("entity_signals")
        )
        worldbook_entity_ids = self._coerce_str_list(
            metadata_dict.get("worldbook_entity_ids") or metadata_dict.get("entity_ids")
        )
        structured_metadata = RAGMetadata(
            source_path=metadata_dict.get("source") or metadata_dict.get("source_path"),
            category=metadata_dict.get("category"),
            tags=merged_tags,
            entity_ids=worldbook_entity_ids,
            relations=relations,
            involves_characters=self._coerce_str_list(metadata_dict.get("worldbook_involves_characters")),
            involves_locations=self._coerce_str_list(metadata_dict.get("worldbook_involves_locations")),
            involves_factions=self._coerce_str_list(metadata_dict.get("worldbook_involves_factions")),
            involves_items=self._coerce_str_list(metadata_dict.get("worldbook_involves_items")),
            relation_types=relation_types,
            entity_signals=entity_signals,
            extra={
                k: v
                for k, v in metadata_dict.items()
                if k
                not in {
                    "source",
                    "source_path",
                    "category",
                    "tags",
                    "worldbook_tags",
                    "worldbook_entity_ids",
                    "entity_ids",
                    "worldbook_relations",
                    "relations",
                    "worldbook_involves_characters",
                    "worldbook_involves_locations",
                    "worldbook_involves_factions",
                    "worldbook_involves_items",
                    "worldbook_relation_types",
                    "relation_types",
                    "worldbook_entity_signals",
                    "entity_signals",
                }
            },
        )
        matched_terms = self._build_matched_terms(hit.text, query_terms or []) if query_terms else None
        score_breakdown = (
            RagScoreBreakdown(
                alpha=self.hybrid_alpha,
                beta=self.hybrid_beta,
                raw_vector_score=hit.vector_score,
                raw_keyword_score=hit.keyword_score,
                # 當前流程尚未做額外正規化，直接沿用原始分數。
                vector_norm=hit.vector_score,
                keyword_norm=hit.keyword_score,
                hybrid_score=hit.score,
                matched_terms=matched_terms or None,
            )
            if include_breakdown
            else None
        )
        scores = RAGScoreUnified(
            vector_score=hit.vector_score,
            keyword_score=hit.keyword_score,
            hybrid_score=hit.score,
            breakdown=score_breakdown,
        )
        chunk_index = self._normalize_chunk_index(hit.chunk_id)
        doc_id = str(hit.document_id)
        chunk_id = str(hit.chunk_id) if hit.chunk_id is not None else None

        return RAGHitUnified(
            doc_id=doc_id,
            project_id=hit.project_id,
            novel_id=hit.novel_id,
            chunk_id=chunk_id,
            chunk_index=chunk_index,
            content=hit.text,
            scores=scores,
            metadata=structured_metadata,
            rank=rank,
            matched_terms=matched_terms or None,
            score_breakdown=score_breakdown,
            # Backward compatibility
            id=doc_id,
            document_id=doc_id,
            text=hit.text,
            score=hit.score,
            hybrid_score=hit.score,
            vector_score=hit.vector_score,
            keyword_score=hit.keyword_score,
        )

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        return [t for t in (text or "").lower().replace("\n", " ").split(" ") if t]

    @staticmethod
    def _normalize_chunk_index(chunk_id: Optional[Any]) -> Optional[int]:
        try:
            return int(chunk_id) if chunk_id is not None else None
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _coerce_str_list(raw: Any) -> List[str]:
        if raw is None:
            return []
        if isinstance(raw, (list, tuple, set)):
            return [str(item) for item in raw if item is not None and str(item)]
        return [str(raw)] if str(raw) else []

    @staticmethod
    def _coerce_relations(raw: Any) -> List[Dict[str, Any]]:
        if raw is None:
            return []
        if isinstance(raw, dict):
            return [dict(raw)]
        results: List[Dict[str, Any]] = []
        for item in raw if isinstance(raw, list) else []:
            if isinstance(item, dict):
                results.append(dict(item))
        return results

    @staticmethod
    def _coerce_entity_signals(raw: Any) -> Dict[str, Any]:
        if not isinstance(raw, dict):
            return {}
        return {str(k): v for k, v in raw.items()}

    @staticmethod
    def _derive_relation_types(relations: Sequence[Dict[str, Any]]) -> List[str]:
        types: set[str] = set()
        for rel in relations:
            rel_type = rel.get("relation_type") if isinstance(rel, dict) else None
            if not rel_type and isinstance(rel, dict):
                rel_type = rel.get("type")
            if rel_type:
                types.add(str(rel_type))
        return sorted(types)

    def _build_matched_terms(self, content: str, query_terms: Sequence[str]) -> List[RagMatchedTerm]:
        seen = set()
        results: List[RagMatchedTerm] = []
        lowered = (content or "").lower()
        for term in query_terms:
            normalized = term.lower()
            if not normalized or normalized in seen:
                continue
            seen.add(normalized)
            positions: List[int] = []
            start = 0
            while True:
                idx = lowered.find(normalized, start)
                if idx == -1:
                    break
                positions.append(idx)
                start = idx + len(normalized)
            if positions:
                results.append(RagMatchedTerm(term=term, positions=positions))
            else:
                results.append(RagMatchedTerm(term=term))
        return results

    async def ingest_texts(
        self,
        *,
        project_id: Optional[str],
        novel_id: Optional[str] = None,
        texts: List[str],
        source: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> int:
        """快捷 ingest：預設每段文本為一個 chunk。"""
        if not texts:
            return 0
        normalized_project = project_id or DEFAULT_PROJECT_ID
        base_metadata = dict(metadata or {})
        base_metadata.setdefault("project_id", normalized_project)
        if novel_id:
            base_metadata.setdefault("novel_id", novel_id)
        embeddings = await self.embedding_service.embed_texts(texts)
        chunks: List[RagStoredChunk] = []
        for idx, text in enumerate(texts):
            chunks.append(
                RagStoredChunk(
                    id=uuid4().hex,
                    project_id=normalized_project,
                    novel_id=novel_id,
                    source=source,
                    chunk_id=str(idx),
                    text=text,
                    embedding=embeddings[idx] if idx < len(embeddings) else [],
                    metadata=base_metadata,
                    hash=None,
                )
            )
        return await self.vector_store.upsert_rag_chunks(chunks)


_shared_rag_engine: Optional[RagEngineService] = None


def get_default_rag_engine() -> RagEngineService:
    global _shared_rag_engine
    if _shared_rag_engine is None:
        _shared_rag_engine = RagEngineService()
    return _shared_rag_engine
