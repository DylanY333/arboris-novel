from __future__ import annotations

"""
章节上下文组装服务：负责调用向量库检索上下文，并对结果做基础格式化。

所有关键步骤均包含中文注释，方便团队理解 RAG 流程。
"""

import logging
from dataclasses import dataclass
from typing import List, Optional

from ..core.config import settings
from ..services.llm_service import LLMService
from .rerank_service import RerankService
from .vector_store_service import RetrievedChunk, RetrievedSummary, VectorStoreService

logger = logging.getLogger(__name__)


@dataclass
class ChapterRAGContext:
    """封装检索得到的上下文结果。"""

    query: str
    chunks: List[RetrievedChunk]
    summaries: List[RetrievedSummary]

    def chunk_texts(self) -> List[str]:
        """将检索到的 chunk 转换成带序号的 Markdown 段落。"""
        lines = []
        for idx, chunk in enumerate(self.chunks, start=1):
            title = chunk.chapter_title or f"第{chunk.chapter_number}章"
            lines.append(
                f"### Chunk {idx}(来源：{title})\n{chunk.content.strip()}"
            )
        return lines

    def summary_lines(self) -> List[str]:
        """整理章节摘要，方便直接插入 Prompt。"""
        lines = []
        for summary in self.summaries:
            lines.append(
                f"- 第{summary.chapter_number}章 - {summary.title}:{summary.summary.strip()}"
            )
        return lines


class ChapterContextService:
    """章节上下文服务，整合查询、格式化与容错逻辑。"""

    def __init__(
        self,
        *,
        llm_service: LLMService,
        vector_store: Optional[VectorStoreService] = None,
        rerank_service: Optional[RerankService] = None,
    ) -> None:
        self._llm_service = llm_service
        self._vector_store = vector_store
        self._rerank_service_override = rerank_service
        self._rerank_cache: dict[tuple[str, str], RerankService] = {}

    async def retrieve_for_generation(
        self,
        *,
        project_id: str,
        query_text: str,
        user_id: int,
        top_k_chunks: Optional[int] = None,
        top_k_summaries: Optional[int] = None,
    ) -> ChapterRAGContext:
        """根据章节摘要构造检索向量，并返回 RAG 上下文。"""
        query = self._normalize(query_text)
        if not settings.vector_store_enabled or not self._vector_store:
            logger.error("向量库未启用或初始化失败，跳过检索: project=%s", project_id)
            return ChapterRAGContext(query=query, chunks=[], summaries=[])

        # get_embedding 会自动根据配置选择正确的模型
        embedding = await self._llm_service.get_embedding(query, user_id=user_id)
        if not embedding:
            logger.warning("检索查询向量生成失败: project=%s chapter_query=%s", project_id, query)
            return ChapterRAGContext(query=query, chunks=[], summaries=[])

        chunks = await self._vector_store.query_chunks(
            project_id=project_id,
            embedding=embedding,
            top_k=top_k_chunks,
        )
        summaries = await self._vector_store.query_summaries(
            project_id=project_id,
            embedding=embedding,
            top_k=top_k_summaries,
        )

        keyword_ranked = self._keyword_prefilter(query, list(chunks), top_k_chunks)
        if keyword_ranked is not None:
            chunks = keyword_ranked

        rerank_service = await self._resolve_rerank_service(user_id)
        if rerank_service and chunks:
            chunks = await rerank_service.rerank_chunks(query, chunks)

        logger.info(
            "章节上下文检索完成: project=%s chunks=%d summaries=%d query_preview=%s",
            project_id,
            len(chunks),
            len(summaries),
            query[:80],
        )
        return ChapterRAGContext(query=query, chunks=chunks, summaries=summaries)

    @staticmethod
    def _normalize(text: str) -> str:
        """统一压缩空白字符，避免影响检索效果。"""
        return " ".join(text.split())

    async def _resolve_rerank_service(self, user_id: int) -> Optional[RerankService]:
        if self._rerank_service_override is not None:
            return self._rerank_service_override if self._rerank_service_override.is_available() else None

        config = await self._llm_service.get_rerank_config(user_id, override=None)
        provider = (config.get("provider") or "").lower()
        model = config.get("model") or settings.rerank_model
        if not provider:
            return None

        cache_key = (provider, model or "")
        if cache_key not in self._rerank_cache:
            service = RerankService(provider=provider, model=model)
            if not service.is_available():
                return None
            self._rerank_cache[cache_key] = service
        return self._rerank_cache[cache_key]

    def _keyword_prefilter(
        self,
        query: str,
        chunks: List[RetrievedChunk],
        limit: Optional[int],
    ) -> Optional[List[RetrievedChunk]]:
        """以簡易關鍵詞頻次作為第一層過濾，減少重排序工作量。"""
        if not chunks or not query.strip():
            return None
        tokens = [token.strip().lower() for token in query.split() if len(token.strip()) > 1]
        if not tokens:
            return None

        def score_chunk(chunk: RetrievedChunk) -> int:
            content = chunk.content.lower()
            return sum(content.count(token) for token in tokens)

        ranked = sorted(chunks, key=score_chunk, reverse=True)
        effective_limit = limit or settings.vector_top_k_chunks
        if effective_limit and len(ranked) > effective_limit:
            return ranked[:effective_limit]
        return ranked

    async def build_context_packet(
        self,
        *,
        project_id: str,
        query_text: str,
        user_id: int,
        top_k_chunks: Optional[int] = None,
        top_k_summaries: Optional[int] = None,
    ) -> dict:
        """
        提供給 API 的簡化上下文包格式。

        後續可在此處插入 MMR/SCQA/Anchor 治理邏輯與評分。
        """
        rag = await self.retrieve_for_generation(
            project_id=project_id,
            query_text=query_text,
            user_id=user_id,
            top_k_chunks=top_k_chunks,
            top_k_summaries=top_k_summaries,
        )
        return {
            "query": rag.query,
            "chunks": [
                {
                    "id": chunk.id,
                    "chapter_id": chunk.chapter_id,
                    "chapter_number": chunk.chapter_number,
                    "chapter_title": chunk.chapter_title,
                    "content": chunk.content,
                    "score": getattr(chunk, "score", None),
                }
                for chunk in rag.chunks
            ],
            "summaries": [
                {
                    "chapter_id": summary.chapter_id,
                    "chapter_number": summary.chapter_number,
                    "title": summary.title,
                    "summary": summary.summary,
                }
                for summary in rag.summaries
            ],
        }


__all__ = [
    "ChapterContextService",
    "ChapterRAGContext",
]
