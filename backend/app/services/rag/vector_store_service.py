from __future__ import annotations

import asyncio
import hashlib
import json
import logging
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set

from ..vector_store_service import (
    DEFAULT_PROJECT_ID,
    RagStoredChunk as LegacyStoredChunk,
    VectorStoreService as LegacyVectorStoreService,
)

logger = logging.getLogger(__name__)

RagStoredChunk = LegacyStoredChunk


class VectorStoreService:
    """
    RAG v2 專用的薄封裝：
    - 支援 hash 查重
    - 可降級：後端失效時僅記錄警告，不阻塞流程
    """

    def __init__(self, backend: Optional[LegacyVectorStoreService] = None) -> None:
        try:
            self.backend = backend or LegacyVectorStoreService()
        except Exception as exc:  # pragma: no cover - 後端初始化失敗時降級
            logger.warning("Vector store backend unavailable, ingestion will skip persistence: %s", exc)
            self.backend = None

    def compute_chunk_hash(self, text: str, metadata: Optional[Dict[str, Any]]) -> str:
        try:
            return LegacyVectorStoreService._compute_chunk_hash(text, metadata)
        except Exception:
            base = text + json.dumps(metadata or {}, ensure_ascii=False, sort_keys=True)
            return hashlib.sha256(base.encode("utf-8")).hexdigest()

    async def find_existing_hashes(self, hashes: Sequence[str]) -> Set[str]:
        if not hashes or not self.backend:
            return set()
        try:
            await self.backend.ensure_rag_schema()
        except Exception as exc:  # pragma: no cover - schema 構建失敗時直接跳過查重
            logger.warning("Skip existing-hash check because schema is unavailable: %s", exc)
            return set()

        def _query() -> Set[str]:
            conn = self.backend._get_rag_conn()  # noqa: SLF001 - 復用現有連線
            placeholders = ",".join("?" for _ in hashes)
            sql = f"SELECT hash FROM rag_documents WHERE hash IN ({placeholders})"
            cur = conn.execute(sql, list(hashes))
            rows = cur.fetchall()
            return {row["hash"] for row in rows if "hash" in row.keys()}

        try:
            return await asyncio.to_thread(_query)
        except Exception as exc:  # pragma: no cover - 查詢失敗時忽略
            logger.warning("Failed to check existing hashes, continue without dedupe: %s", exc)
            return set()

    async def upsert_chunks(self, chunks: Iterable[RagStoredChunk]) -> int:
        items = list(chunks)
        if not items or not self.backend:
            return 0
        try:
            await self.backend.ensure_rag_schema()
            return await self.backend.upsert_rag_chunks(items)
        except Exception as exc:  # pragma: no cover - 寫入失敗不阻塞
            logger.warning("Vector store upsert failed, skipped: %s", exc)
            return 0


__all__ = ["VectorStoreService", "RagStoredChunk", "DEFAULT_PROJECT_ID"]
