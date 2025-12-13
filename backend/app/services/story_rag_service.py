from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from .rag_engine_service import RagEngineService, get_default_rag_engine
from ..schemas.rag import RAGSearchRequest
from ..models.rag_snippet_models import RagSnippet

logger = logging.getLogger(__name__)


class StoryRagService:
    """
    RAG + StoryEngine Payload Builder
    - build_rag_snippets: 以 query 搜尋並轉成 RagSnippet 結構
    - build_story_payload_with_rag: 將 rag_snippets 注入 story payload
    """

    def __init__(self, rag_engine: Optional[RagEngineService] = None) -> None:
        self.rag_engine = rag_engine or get_default_rag_engine()

    async def build_rag_snippets(self, query: str, top_k: int = 5) -> List[RagSnippet]:
        if not query or top_k <= 0:
            return []
        try:
            response = await self.rag_engine.search(RAGSearchRequest(query=query, top_k=top_k))
            hits = response.hits
        except Exception as exc:  # pragma: no cover - 防禦性
            logger.warning("RAG search failed in StoryRagService: %s", exc)
            return []
        snippets: List[RagSnippet] = []
        for h in hits:
            text = getattr(h, "text", "") or ""
            score = float(getattr(h, "score", 0.0) or 0.0)
            metadata = h.metadata.model_dump() if hasattr(h, "metadata") else {}
            snippets.append(
                RagSnippet(
                    document_id=getattr(h, "document_id", None) or getattr(h, "id", None),
                    chunk_id=getattr(h, "chunk_id", None),
                    text=text,
                    score=score,
                    metadata=metadata,
                )
            )
        return snippets

    async def build_story_payload_with_rag(
        self,
        user_prompt: str,
        rag_top_k: int = 5,
        base_payload: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        payload: Dict[str, Any] = base_payload.copy() if base_payload else {}
        payload.setdefault("user_prompt", user_prompt)
        rag_snippets = await self.build_rag_snippets(user_prompt, top_k=rag_top_k)
        payload["rag_snippets"] = [s.model_dump() for s in rag_snippets]
        return payload


_shared_story_rag_service: Optional[StoryRagService] = None


def get_default_story_rag_service() -> StoryRagService:
    """Lazy singleton accessor."""
    global _shared_story_rag_service
    if _shared_story_rag_service is None:
        _shared_story_rag_service = StoryRagService()
    return _shared_story_rag_service
