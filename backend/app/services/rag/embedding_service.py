from __future__ import annotations

import asyncio
import hashlib
import logging
from dataclasses import dataclass
from typing import List, MutableMapping, Optional, Protocol, Sequence

from ...core.config import settings
from ..embedding_service import (
    EmbeddingService as LegacyEmbeddingService,
    get_default_embedding_service,
)

logger = logging.getLogger(__name__)


class EmbeddingCache(Protocol):
    async def get(self, key: str) -> Optional[List[float]]:
        ...

    async def set(self, key: str, embedding: List[float]) -> None:
        ...


@dataclass
class EmbeddingBatchResult:
    embeddings: List[List[float]]
    from_cache: int = 0


class InMemoryEmbeddingCache:
    """簡易記憶體快取，避免重複計算相同文本的向量。"""

    def __init__(self) -> None:
        self._store: MutableMapping[str, List[float]] = {}
        self._lock = asyncio.Lock()

    async def get(self, key: str) -> Optional[List[float]]:
        return self._store.get(key)

    async def set(self, key: str, embedding: List[float]) -> None:
        async with self._lock:
            self._store[key] = embedding


class EmbeddingService:
    """
    新版 RAG 專用嵌入服務。
    - 支援簡易快取，避免重複計算
    - 後端失敗時回退 hash 向量
    """

    def __init__(
        self,
        *,
        backend: Optional[LegacyEmbeddingService] = None,
        cache: Optional[EmbeddingCache] = None,
        fallback_dim: Optional[int] = None,
    ) -> None:
        self.backend = backend or get_default_embedding_service()
        self.cache = cache or InMemoryEmbeddingCache()
        self.fallback_dim = fallback_dim or settings.embedding_model_vector_size or 64

    async def embed_text(self, text: str) -> List[float]:
        result = await self.embed_texts([text])
        return result.embeddings[0] if result.embeddings else []

    async def embed_texts(self, texts: Sequence[str]) -> EmbeddingBatchResult:
        if not texts:
            return EmbeddingBatchResult(embeddings=[], from_cache=0)

        cache_hits = 0
        cached_embeddings: List[Optional[List[float]]] = [None] * len(texts)
        missing_indices: List[int] = []
        for idx, raw in enumerate(texts):
            text = raw or ""
            key = self._make_cache_key(text)
            try:
                cached = await self.cache.get(key) if self.cache else None
            except Exception:  # pragma: no cover - 快取異常不影響流程
                cached = None
            if cached is not None:
                cache_hits += 1
                cached_embeddings[idx] = cached
            else:
                missing_indices.append(idx)

        freshly_embedded: List[List[float]] = []
        if missing_indices:
            missing_texts = [texts[i] or "" for i in missing_indices]
            try:
                freshly_embedded = await self.backend.embed_texts(missing_texts)
            except Exception as exc:  # pragma: no cover - 嵌入模型故障回退
                logger.warning("Embedding backend failed, fallback to hash vectors: %s", exc)
                freshly_embedded = [self._fallback_embedding(t) for t in missing_texts]
            else:
                # 保險：即便後端返回長度不符也能容錯
                if len(freshly_embedded) != len(missing_texts):
                    logger.warning(
                        "Embedding backend returned %s vectors for %s texts, fallback for mismatch.",
                        len(freshly_embedded),
                        len(missing_texts),
                    )
                    freshly_embedded = [self._fallback_embedding(t) for t in missing_texts]

            for offset, idx in enumerate(missing_indices):
                embedding = freshly_embedded[offset] if offset < len(freshly_embedded) else []
                cached_embeddings[idx] = embedding
                try:
                    if self.cache:
                        await self.cache.set(self._make_cache_key(texts[idx] or ""), embedding)
                except Exception:  # pragma: no cover - 快取異常忽略
                    logger.debug("Failed to write embedding cache for idx=%s", idx)

        embeddings: List[List[float]] = [
            emb if emb is not None else self._fallback_embedding(texts[idx] or "")
            for idx, emb in enumerate(cached_embeddings)
        ]
        return EmbeddingBatchResult(embeddings=embeddings, from_cache=cache_hits)

    def _make_cache_key(self, text: str) -> str:
        return hashlib.sha256(text.encode("utf-8")).hexdigest()

    def _fallback_embedding(self, text: str) -> List[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        repeated = (digest * ((self.fallback_dim // len(digest)) + 1))[: self.fallback_dim]
        return [b / 255.0 for b in repeated]


__all__ = [
    "EmbeddingService",
    "EmbeddingBatchResult",
    "EmbeddingCache",
    "InMemoryEmbeddingCache",
]
