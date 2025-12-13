from __future__ import annotations

from typing import Any, Dict, List, Optional
from uuid import uuid4

from ..core.config import settings
from .embedding_service import EmbeddingService, get_default_embedding_service
from .vector_store_service import RagStoredChunk, VectorStoreService


class IngestPipeline:
    """文本→chunk→embedding→向量庫 的最小可用流程。"""

    def __init__(
        self,
        *,
        embedding_service: Optional[EmbeddingService] = None,
        vector_store: Optional[VectorStoreService] = None,
        chunk_size: Optional[int] = None,
        chunk_overlap: Optional[int] = None,
    ) -> None:
        self.embedding_service = embedding_service or get_default_embedding_service()
        self.vector_store = vector_store or VectorStoreService()
        self.chunk_size = chunk_size or settings.vector_chunk_size
        self.chunk_overlap = chunk_overlap if chunk_overlap is not None else settings.vector_chunk_overlap

    async def ingest_text(
        self,
        *,
        text: str,
        project_id: Optional[str] = None,
        source: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> int:
        payload = text.strip() if text else ""
        if not payload:
            return 0
        chunks = self._chunk_text(payload)
        embeddings = await self.embedding_service.embed_texts(chunks)

        records: List[RagStoredChunk] = []
        for idx, chunk in enumerate(chunks):
            base_meta = dict(metadata or {})
            base_meta["chunk_index"] = idx
            records.append(
                RagStoredChunk(
                    id=uuid4().hex,
                    project_id=project_id,
                    source=source,
                    chunk_id=str(idx),
                    text=chunk,
                    embedding=embeddings[idx] if idx < len(embeddings) else [],
                    metadata=base_meta,
                    hash=None,
                )
            )
        return await self.vector_store.upsert_rag_chunks(records)

    def _chunk_text(self, text: str) -> List[str]:
        """簡易按長度切分，保留配置的重疊區間。"""
        if not text:
            return []
        target = max(self.chunk_size, 200)
        overlap = min(self.chunk_overlap, target // 2)
        chunks: List[str] = []
        start = 0
        while start < len(text):
            end = min(start + target, len(text))
            chunk = text[start:end]
            chunks.append(chunk.strip())
            if end == len(text):
                break
            start = end - overlap
        return [c for c in chunks if c]
