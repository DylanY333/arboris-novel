from __future__ import annotations

import hashlib
import logging
import asyncio
from functools import lru_cache
from typing import List, Optional
from abc import ABC, abstractmethod
from fastapi import HTTPException

logger = logging.getLogger(__name__)

try:
    from sentence_transformers import SentenceTransformer  # type: ignore
except ImportError:  # pragma: no cover - optional dependency
    SentenceTransformer = None  # type: ignore


class BaseEmbeddingBackend(ABC):
    """Abstract backend interface for embedding generation."""

    @abstractmethod
    def embed_text(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        raise NotImplementedError

    @abstractmethod
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Generate embeddings for a batch of texts."""
        raise NotImplementedError


class FakeEmbeddingBackend(BaseEmbeddingBackend):
    """
    Deterministic hash-based backend for development/testing.

    Same input -> same vector; no external dependencies.
    """

    def __init__(self, dim: int = 64) -> None:
        self.dim = dim

    def _hash_to_vector(self, text: str) -> List[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        repeated = (digest * ((self.dim // len(digest)) + 1))[: self.dim]
        return [b / 255.0 for b in repeated]

    def embed_text(self, text: str) -> List[float]:
        return self._hash_to_vector(text)

    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        return [self._hash_to_vector(t) for t in texts]


class EmbeddingService:
    """
    提供文本嵌入；優先使用本地模型，失敗則回退 hash 向量。
    對外介面保持簡單：embed_text / embed_texts。
    """

    def __init__(self, model_name: str = "BAAI/bge-small-zh-v1.5"):
        self.model_name = model_name
        self._model: Optional[BaseEmbeddingBackend] = None
        if SentenceTransformer is None:
            logger.warning("sentence-transformers not installed，將使用 hash 向量回退。")
        else:
            try:
                model = SentenceTransformer(self.model_name)
                self._model = model  # type: ignore[assignment]
                logger.info("Embedding model loaded: %s", self.model_name)
            except Exception as exc:  # pragma: no cover - 下載/初始化失敗
                logger.warning("載入嵌入模型失敗，改用 hash 回退: %s", exc)
                self._model = None

    async def embed_text(self, text: str) -> List[float]:
        if not text:
            return []
        vectors = await self.embed_texts([text])
        return vectors[0] if vectors else []

    async def embed_texts(self, texts: List[str]) -> List[List[float]]:
        if not texts:
            return []
        if self._model:
            try:
                loop = asyncio.get_running_loop()
                vecs = await loop.run_in_executor(
                    None, lambda: self._model.encode(texts, convert_to_numpy=False)  # type: ignore[call-arg]
                )
                return [list(v) for v in vecs]
            except Exception as exc:  # pragma: no cover - 推理失敗回退
                logger.warning("模型嵌入失敗，回退 hash：%s", exc)
        try:
            return [self._hash_embedding(t) for t in texts]
        except Exception as exc:
            logger.error("Embedding generation failed: %s", exc)
            raise HTTPException(status_code=500, detail="embedding generation failed")

    @staticmethod
    @lru_cache(maxsize=2048)
    def _hash_embedding(text: str) -> List[float]:
        h = hashlib.sha256(text.encode("utf-8")).digest()
        # 生成長度 64 的穩定向量（每個 byte 正規化到 0-1）
        return [b / 255.0 for b in h] * 2  # 32 bytes -> 64 dims


_shared_embedding_service: Optional[EmbeddingService] = None


def get_default_embedding_service() -> EmbeddingService:
    global _shared_embedding_service
    if _shared_embedding_service is None:
        _shared_embedding_service = EmbeddingService()
    return _shared_embedding_service
