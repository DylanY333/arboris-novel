from __future__ import annotations

"""
重排序服务：封装 FlagEmbedding Reranker 的加载与调用，支持可选依赖。
"""

import asyncio
import logging
from typing import Iterable, List, Optional, Sequence, Tuple

from ..core.config import settings
from .vector_store_service import RetrievedChunk

logger = logging.getLogger(__name__)

try:  # pragma: no cover - FlagEmbedding 仅在启用本地 rerank 时才是必需依赖
    from FlagEmbedding import FlagReranker
except ImportError:  # pragma: no cover - 缺少依赖时提供友好提示
    FlagReranker = None


class RerankService:
    """封装重排序模型的加载与调用逻辑。"""

    def __init__(self, provider: Optional[str] = None, model: Optional[str] = None) -> None:
        resolved_provider = provider or settings.rerank_provider or ""
        self._provider = resolved_provider.lower()
        if model:
            if model.startswith(("~", "/", ".")) or "/" in model:
                self._model_name = settings.resolve_model_path(model)
            else:
                self._model_name = model
        else:
            self._model_name = settings.rerank_model_path
        self._reranker = None

        if not self._provider:
            logger.info("未启用重排序服务。")
        elif self._provider != "local_bge":
            logger.warning("当前仅支持 local_bge 重排序提供方，收到=%s", self._provider)

    def is_available(self) -> bool:
        """是否具备可用的 rerank 模型。"""
        if not self._provider or self._provider != "local_bge":
            return False
        if FlagReranker is None:
            logger.error("缺少 FlagEmbedding 依赖，无法使用本地重排序模型。")
            return False
        return True

    async def rerank_chunks(
        self,
        query: str,
        chunks: Sequence[RetrievedChunk],
    ) -> List[RetrievedChunk]:
        """根据查询语句对检索到的 chunk 重新排序，提升相关性。"""
        if not self.is_available() or not chunks:
            return list(chunks)

        pairs = [(query, chunk.content) for chunk in chunks]
        scores = await self._compute_scores(pairs)
        if not scores:
            return list(chunks)

        scored = list(zip(chunks, scores))
        scored.sort(key=lambda item: item[1], reverse=True)
        reranked = []
        for chunk, score in scored:
            reranked.append(
                RetrievedChunk(
                    content=chunk.content,
                    chapter_number=chunk.chapter_number,
                    chapter_title=chunk.chapter_title,
                    score=score,
                    metadata=chunk.metadata,
                )
            )
        return reranked

    async def _compute_scores(self, pairs: Iterable[Tuple[str, str]]) -> Optional[List[float]]:
        reranker = self._load_reranker()
        loop = asyncio.get_running_loop()

        def _run() -> List[float]:
            result = reranker.compute_score(list(pairs), normalize=True)
            if isinstance(result, (list, tuple)):
                return list(result)
            # FlagReranker 在 normalize=True 时返回 list[float]
            return [float(result)]

        try:
            return await loop.run_in_executor(None, _run)
        except Exception as exc:  # pragma: no cover - 模型推理异常仅记录日志
            logger.error("重排序模型推理失败: %s", exc, exc_info=True)
            return None

    def _load_reranker(self):
        if self._reranker is not None:
            return self._reranker
        if FlagReranker is None:  # pragma: no cover - 运行时避免重复提示
            raise RuntimeError("缺少 FlagEmbedding 依赖，无法加载重排序模型")

        model_name = self._model_name or "BAAI/bge-reranker-base"
        try:
            reranker = FlagReranker(model_name, use_fp16=True)
        except Exception as exc:  # pragma: no cover - 模型加载失败仅记录日志
            logger.error("加载重排序模型失败: model=%s error=%s", model_name, exc, exc_info=True)
            raise RuntimeError(f"載入重排序模型失敗：{exc}") from exc

        self._reranker = reranker
        logger.info("已加载本地重排序模型: %s", model_name)
        return reranker


__all__ = ["RerankService"]
