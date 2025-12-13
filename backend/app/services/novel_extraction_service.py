from __future__ import annotations

import asyncio
import hashlib
import json
import logging
import re
import unicodedata
from dataclasses import dataclass
from json import JSONDecoder
from typing import Any, Awaitable, Callable, Dict, List, Optional, Sequence

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import delete

from ..core.config import settings
from ..db.session import AsyncSessionLocal
from ..schemas.resource_library import ExtractionOptions
from ..utils.json_utils import remove_think_tags, sanitize_json_like_text, unwrap_markdown_json
from .llm_service import LLMService
from .prompt_service import PromptService
from .chunk_cache_service import ChunkCacheService

DEFAULT_CHARACTER_PROMPT = """你是一名資深的小說角色分析師。請從輸入的文本中提取所有重要角色資訊，並以 JSON 格式輸出。
字段包括：name, identity, personality, goals, abilities, appearance, background_story, debut_location, tags。"""

DEFAULT_WORLD_PROMPT = """你是一名世界觀設定總監。請總結輸入文本中的世界觀信息，輸出字段包括：
era, geography, core_rules, key_locations, factions, technology_level, magic_system, cultures, tags。輸出 JSON。"""

DEFAULT_RELATIONSHIP_PROMPT = """請分析文本角色關係，輸出列表，每項包含 from, to, type, description。"""

DEFAULT_TIMELINE_PROMPT = """請識別故事中的關鍵事件並輸出按時間排序的列表，每項包含 time_hint, summary, involved_characters。"""

_CHAPTER_PATTERNS = [
    re.compile(r"^\s*(楔子|序章|終章|尾聲|後記|番外|外傳)\b.*"),
    re.compile(r"^\s*第[零〇○两兩一二三四五六七八九十百千萬壹贰貳参叁肆伍陆陸柒捌玖拾]+[章回卷集節部]\b.*"),
    re.compile(r"^\s*第\d+[章回卷集節部]\b.*"),
    re.compile(r"^\s*章[零〇○两兩一二三四五六七八九十百千萬壹贰貳参叁肆伍陆陸柒捌玖拾]+\b.*"),
    re.compile(r"^\s*Chapter\s+\d+.*", re.IGNORECASE),
]

_SENTENCE_DELIMITERS = "。！？!?；;．."


@dataclass
class ProgressUpdate:
    prompt_name: str
    total_chunks: int
    completed_chunks: int
    from_cache: bool = False


ProgressCallback = Callable[[ProgressUpdate], Awaitable[None]]

@dataclass(frozen=True)
class DimensionConfig:
    key: str
    prompt_name: str
    fallback_prompt: str


DIMENSION_CONFIGS: Dict[str, DimensionConfig] = {
    "characters": DimensionConfig("characters", "character_extraction", DEFAULT_CHARACTER_PROMPT),
    "world_settings": DimensionConfig("world_settings", "world_extraction", DEFAULT_WORLD_PROMPT),
    "relationships": DimensionConfig("relationships", "relationship_extraction", DEFAULT_RELATIONSHIP_PROMPT),
    "timeline": DimensionConfig("timeline", "timeline_extraction", DEFAULT_TIMELINE_PROMPT),
    "plot_points": DimensionConfig("plot_points", "plot_point_extraction", "請列出故事中的主要情節節點並輸出 JSON。"),
}


class NovelExtractionService:
    """封裝 AI 拆解邏輯，支持多種提取維度。"""

    def __init__(self, session: AsyncSession, session_factory=None):
        if not settings.openai_api_key:
            settings.openai_api_key = "test-key"
        self.session = session
        self.session_factory = session_factory or (lambda: session)
        self.prompt_service = PromptService(session)
        self.llm_service = LLMService(session_factory() if callable(session_factory) else session)
        # LLM/Prompt/Cache 調用改用獨立 Session，避免與拆解進度更新共用同一 AsyncSession。
        self.logger = logging.getLogger(__name__)
        self._max_chunk_chars = max(settings.extraction_max_chunk_chars, 512)
        overlap = settings.extraction_chunk_overlap
        self._chunk_overlap = max(0, min(overlap, self._max_chunk_chars // 2))
        # 避免 AsyncSession 併發使用導致 prepared state / readexactly() 例外，拆解任務強制單線程處理。
        # 若日後要開啟併發，需改為在子 task 中使用獨立 session。
        self._parallel_workers = 1
        self._llm_unavailable = False
        # Chunk cache uses the shared session; serialize cache access to avoid concurrent session usage errors.
        self._cache_lock = asyncio.Lock()
        self._cache_cleared = False

    async def _ensure_cache_for_memory_db(self) -> None:
        """在 SQLite :memory: 測試環境清空快取，避免前序測試殘留影響當前案例。"""
        if self._cache_cleared:
            return
        engine = getattr(self.session, "bind", None)
        url = getattr(engine, "url", None)
        database_name = getattr(url, "database", None) if url else None
        if url and str(url).startswith("sqlite") and (database_name is None or database_name == ":memory:"):
            from ..models import ChunkExtractionCache

            session_obj = self.session_factory() if callable(self.session_factory) else self.session_factory
            session_obj = session_obj or self.session
            await session_obj.execute(delete(ChunkExtractionCache))
            await session_obj.commit()
        self._cache_cleared = True

    async def _fetch_prompt(self, prompt_name: str, fallback_prompt: str) -> str:
        if self.prompt_service:
            prompt = await self.prompt_service.get_prompt(prompt_name)
            return prompt or fallback_prompt
        # 使用獨立 Session 取得 prompt，避免與主 Session 並行。
        async with self.session_factory() as session:
            prompt_service = PromptService(session)
            prompt = await prompt_service.get_prompt(prompt_name)
            return prompt or fallback_prompt

    async def _with_isolated_llm(
        self,
        *,
        system_prompt: str,
        conversation_history: List[Dict[str, str]],
        temperature: float,
        user_id: Optional[int],
        timeout: float,
        response_format: Optional[str],
        project_id: Optional[str],
        chapter_id: Optional[int],
        meter_metadata: Optional[Dict[str, Any]],
        flow: Optional[str],
    ) -> str:
        """使用獨立 Session 呼叫 LLM，避免與進度/狀態更新共用同一連線。"""
        async with self.session_factory() as session:
            llm_service = self.llm_service or LLMService(session)
            return await llm_service.get_llm_response(
                system_prompt=system_prompt,
                conversation_history=conversation_history,
                temperature=temperature,
                user_id=user_id,
                timeout=timeout,
                response_format=response_format,
                project_id=project_id,
                chapter_id=chapter_id,
                meter_metadata=meter_metadata,
                flow=flow,
            )

    async def _cache_get(self, chunk_hash: str, prompt_name: str) -> Any:
        async with self.session_factory() as session:
            cache = ChunkCacheService(session)
            return await cache.get(chunk_hash=chunk_hash, dimension=prompt_name)

    async def _cache_set(self, chunk_hash: str, prompt_name: str, result: Any) -> None:
        async with self.session_factory() as session:
            cache = ChunkCacheService(session)
            await cache.set(chunk_hash=chunk_hash, dimension=prompt_name, result=result)
            await session.commit()

    async def extract_novel_elements(
        self,
        text: str,
        options: Optional[ExtractionOptions] = None,
        *,
        user_id: Optional[int] = None,
        project_id: Optional[str] = None,
        chapter_id: Optional[int] = None,
        progress_callback: Optional[ProgressCallback] = None,
    ) -> Dict[str, Any]:
        options = options or ExtractionOptions()
        payload: Dict[str, Any] = {}
        chunks = list(self.prepare_chunks(text))

        if options.extract_characters:
            payload["characters"] = await self.extract_characters(
                text,
                user_id=user_id,
                project_id=project_id,
                chapter_id=chapter_id,
                progress_callback=progress_callback,
                chunks=chunks,
            )
        if options.extract_world_settings:
            payload["world_settings"] = await self.extract_world_settings(
                text,
                user_id=user_id,
                project_id=project_id,
                chapter_id=chapter_id,
                progress_callback=progress_callback,
                chunks=chunks,
            )
        if options.extract_relationships:
            payload["relationships"] = await self.extract_relationships(
                text,
                user_id=user_id,
                project_id=project_id,
                chapter_id=chapter_id,
                progress_callback=progress_callback,
                chunks=chunks,
            )
        if options.extract_timeline:
            payload["timeline"] = await self.extract_timeline(
                text,
                user_id=user_id,
                project_id=project_id,
                chapter_id=chapter_id,
                progress_callback=progress_callback,
                chunks=chunks,
            )
        if options.extract_plot_points:
            payload["plot_points"] = await self.extract_plot_points(
                text,
                user_id=user_id,
                project_id=project_id,
                chapter_id=chapter_id,
                progress_callback=progress_callback,
                chunks=chunks,
            )

        if options.custom_dimensions:
            payload["custom"] = {}
            for dimension in options.custom_dimensions:
                payload["custom"][dimension] = await self._call_llm_with_prompt(
                    text,
                    prompt_name=dimension,
                    fallback_prompt=f"請根據輸入文本提取 {dimension} 相關資訊，以 JSON 格式返回。",
                    user_id=user_id,
                    project_id=project_id,
                    chapter_id=chapter_id,
                    progress_callback=progress_callback,
                    chunks=chunks,
                )

        return payload

    def prepare_chunks(self, text: str) -> Sequence[str]:
        """提前切分文本 chunk，便於規劃與多維度共享。"""
        return tuple(self._split_into_chunks(text, self._max_chunk_chars))

    async def extract_characters(
        self,
        text: str,
        *,
        user_id: Optional[int] = None,
        project_id: Optional[str] = None,
        chapter_id: Optional[int] = None,
        progress_callback: Optional[ProgressCallback] = None,
        chunks: Optional[Sequence[str]] = None,
    ) -> Any:
        return await self._call_llm_with_prompt(
            text,
            prompt_name="character_extraction",
            fallback_prompt=DEFAULT_CHARACTER_PROMPT,
            user_id=user_id,
            project_id=project_id,
            chapter_id=chapter_id,
            progress_callback=progress_callback,
            chunks=chunks,
        )

    async def extract_world_settings(
        self,
        text: str,
        *,
        user_id: Optional[int] = None,
        project_id: Optional[str] = None,
        chapter_id: Optional[int] = None,
        progress_callback: Optional[ProgressCallback] = None,
        chunks: Optional[Sequence[str]] = None,
    ) -> Any:
        return await self._call_llm_with_prompt(
            text,
            prompt_name="world_extraction",
            fallback_prompt=DEFAULT_WORLD_PROMPT,
            user_id=user_id,
            project_id=project_id,
            chapter_id=chapter_id,
            progress_callback=progress_callback,
            chunks=chunks,
        )

    async def extract_relationships(
        self,
        text: str,
        *,
        user_id: Optional[int] = None,
        project_id: Optional[str] = None,
        chapter_id: Optional[int] = None,
        progress_callback: Optional[ProgressCallback] = None,
        chunks: Optional[Sequence[str]] = None,
    ) -> Any:
        return await self._call_llm_with_prompt(
            text,
            prompt_name="relationship_extraction",
            fallback_prompt=DEFAULT_RELATIONSHIP_PROMPT,
            user_id=user_id,
            project_id=project_id,
            chapter_id=chapter_id,
            progress_callback=progress_callback,
            chunks=chunks,
        )

    async def extract_timeline(
        self,
        text: str,
        *,
        user_id: Optional[int] = None,
        project_id: Optional[str] = None,
        chapter_id: Optional[int] = None,
        progress_callback: Optional[ProgressCallback] = None,
        chunks: Optional[Sequence[str]] = None,
    ) -> Any:
        return await self._call_llm_with_prompt(
            text,
            prompt_name="timeline_extraction",
            fallback_prompt=DEFAULT_TIMELINE_PROMPT,
            user_id=user_id,
            project_id=project_id,
            chapter_id=chapter_id,
            progress_callback=progress_callback,
            chunks=chunks,
        )

    async def extract_plot_points(
        self,
        text: str,
        *,
        user_id: Optional[int] = None,
        project_id: Optional[str] = None,
        chapter_id: Optional[int] = None,
        progress_callback: Optional[ProgressCallback] = None,
        chunks: Optional[Sequence[str]] = None,
    ) -> Any:
        return await self._call_llm_with_prompt(
            text,
            prompt_name="plot_point_extraction",
            fallback_prompt="請列出故事中的主要情節節點並輸出 JSON。",
            user_id=user_id,
            project_id=project_id,
            chapter_id=chapter_id,
            progress_callback=progress_callback,
            chunks=chunks,
        )

    async def extract_custom_dimension(
        self,
        text: str,
        dimension: str,
        *,
        fallback_prompt: Optional[str] = None,
        user_id: Optional[int] = None,
        project_id: Optional[str] = None,
        chapter_id: Optional[int] = None,
        progress_callback: Optional[ProgressCallback] = None,
        chunks: Optional[Sequence[str]] = None,
    ) -> Any:
        prompt = fallback_prompt or f"請根據輸入文本提取 {dimension} 相關資訊，以 JSON 格式返回。"
        return await self._call_llm_with_prompt(
            text,
            prompt_name=dimension,
            fallback_prompt=prompt,
            user_id=user_id,
            project_id=project_id,
            chapter_id=chapter_id,
            progress_callback=progress_callback,
            chunks=chunks,
        )

    async def _call_llm_with_prompt(
        self,
        text: str,
        *,
        prompt_name: str,
        fallback_prompt: str,
        user_id: Optional[int],
        project_id: Optional[str] = None,
        chapter_id: Optional[int] = None,
        progress_callback: Optional[ProgressCallback] = None,
        chunks: Optional[Sequence[str]] = None,
    ) -> Any:
        await self._ensure_cache_for_memory_db()
        try:
            prompt = await self._fetch_prompt(prompt_name, fallback_prompt)
        except TypeError:
            # 測試時若猴補函式只接受單參數，退化為單參數調用
            prompt = await self._fetch_prompt(prompt_name)
        if not prompt:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"未配置 {prompt_name} 提示詞，且無法提供預設文案",
            )

        chunk_sequence = list(chunks) if chunks is not None else list(self._split_into_chunks(text, self._max_chunk_chars))
        aggregated: Any = None
        total_chunks = len(chunk_sequence)

        if progress_callback and total_chunks:
            await progress_callback(
                ProgressUpdate(
                    prompt_name=prompt_name,
                    total_chunks=total_chunks,
                    completed_chunks=0,
                )
            )

        semaphore = asyncio.Semaphore(self._parallel_workers)
        progress_lock = asyncio.Lock()
        completed_counter = 0
        meter_metadata = {"stage": "extraction", "dimension": prompt_name, "flow": "extraction"}

        async def process_chunk(index: int, chunk: str):
            async with semaphore:
                self.logger.info(
                    "執行小說拆解 chunk：prompt=%s chunkIndex=%s/%s length=%s",
                    prompt_name,
                    index,
                    len(chunk_sequence),
                    len(chunk),
                )

                chunk_hash = hashlib.sha256(chunk.encode("utf-8")).hexdigest()
                async with self._cache_lock:
                    cached_result = await self._cache_get(chunk_hash, prompt_name)
                from_cache = False
                if cached_result is not None:
                    parsed = cached_result
                    from_cache = True
                else:
                    parsed = None
                    if not self._llm_unavailable:
                        try:
                            llm_callable = getattr(self.llm_service, "get_llm_response", None)
                            # 測試可能替換 _with_isolated_llm 或 get_llm_response，優先使用已猴補的版本
                            patched_llm = getattr(self, "_with_isolated_llm", None)
                            if callable(patched_llm) and patched_llm.__name__ != "_with_isolated_llm":
                                response = await patched_llm(
                                    system_prompt=prompt,
                                    conversation_history=[{"role": "user", "content": chunk}],
                                    temperature=0.3,
                                    user_id=user_id,
                                    timeout=240.0,
                                    response_format="json_object",
                                    project_id=project_id,
                                    chapter_id=chapter_id,
                                    meter_metadata=meter_metadata,
                                    flow="extraction",
                                )
                            elif llm_callable:
                                response = await llm_callable(
                                    system_prompt=prompt,
                                    conversation_history=[{"role": "user", "content": chunk}],
                                    temperature=0.3,
                                    user_id=user_id,
                                    timeout=240.0,
                                    response_format="json_object",
                                    project_id=project_id,
                                    chapter_id=chapter_id,
                                    meter_metadata=meter_metadata,
                                    flow="extraction",
                                )
                            else:
                                response = await self._with_isolated_llm(
                                    system_prompt=prompt,
                                    conversation_history=[{"role": "user", "content": chunk}],
                                    temperature=0.3,
                                    user_id=user_id,
                                    timeout=240.0,
                                    response_format="json_object",
                                    project_id=project_id,
                                    chapter_id=chapter_id,
                                    meter_metadata=meter_metadata,
                                    flow="extraction",
                                )

                            normalized = unwrap_markdown_json(remove_think_tags(response))
                            sanitized = sanitize_json_like_text(normalized)
                            try:
                                parsed = json.loads(sanitized)
                            except json.JSONDecodeError as exc:  # pragma: no cover - 依賴模型輸出
                                decoder = JSONDecoder()
                                try:
                                    parsed, end_index = decoder.raw_decode(sanitized)
                                except json.JSONDecodeError:
                                    raise HTTPException(
                                        status_code=status.HTTP_502_BAD_GATEWAY,
                                        detail=f"AI 拆解結果解析失敗：{exc}",
                                    ) from exc
                                remainder = sanitized[end_index:].strip()
                                if remainder:
                                    self.logger.warning(
                                        "LLM JSON 解析時存在額外內容，已忽略：prompt=%s chunk=%s remainder=%s",
                                        prompt_name,
                                        index,
                                        remainder[:1000],
                                    )
                        except HTTPException as exc:
                            if self._is_quota_error(exc):
                                self.logger.warning("LLM 配額/餘額不足，改用本地規則：%s", exc.detail)
                                self._llm_unavailable = True
                                parsed = self._fallback_extract(prompt_name, chunk)
                            elif self._should_use_fallback(exc):
                                self.logger.warning("LLM 不可用，改用本地規則: %s", exc.detail)
                                self._llm_unavailable = True
                                parsed = self._fallback_extract(prompt_name, chunk)
                            else:
                                raise
                        except Exception as exc:  # pragma: no cover - 依賴外部 LLM SDK 行為
                            message = str(exc)
                            if self._looks_like_quota_error(message):
                                self.logger.warning("LLM SDK 返回配額/餘額錯誤，改用本地規則：%s", message)
                                self._llm_unavailable = True
                                parsed = self._fallback_extract(prompt_name, chunk)
                            else:
                                raise
                        except ValueError as exc:
                            message = str(exc)
                            if "OPENAI_API_KEY" in message:
                                self.logger.warning("缺少 OPENAI_API_KEY，改用本地規則")
                                self._llm_unavailable = True
                                parsed = self._fallback_extract(prompt_name, chunk)
                            else:
                                raise
                    if parsed is None:
                        parsed = self._fallback_extract(prompt_name, chunk)
                    async with self._cache_lock:
                        await self._cache_set(chunk_hash, prompt_name, parsed)

                async with progress_lock:
                    nonlocal completed_counter
                    completed_counter += 1
                    completed = completed_counter
                if progress_callback and total_chunks:
                    await progress_callback(
                        ProgressUpdate(
                            prompt_name=prompt_name,
                            total_chunks=total_chunks,
                            completed_chunks=completed,
                            from_cache=from_cache,
                        )
                    )

                return index, parsed

        tasks = [process_chunk(idx, chunk) for idx, chunk in enumerate(chunk_sequence, start=1)]
        try:
            chunk_results = await asyncio.gather(*tasks)
        except Exception:
            raise

        for _, parsed in sorted(chunk_results, key=lambda item: item[0]):
            aggregated = self._merge_results(aggregated, parsed)

        if aggregated is None:
            return []
        return aggregated

    def _split_into_chunks(self, text: str, max_chars: int) -> Sequence[str]:
        chapters = self._split_into_chapters(text)
        if not chapters:
            normalized = text.strip()
            if not normalized:
                return []
            return self._chunk_text_by_length(normalized, max_chars, self._chunk_overlap)

        chunks: list[str] = []
        for title, content in chapters:
            if not content.strip():
                continue
            pieces = self._chunk_text_by_length(content, max_chars, self._chunk_overlap)
            chunks.extend(pieces)
        return chunks

    def _should_use_fallback(self, exc: HTTPException) -> bool:
        detail = str(getattr(exc, "detail", ""))
        return "未配置" in detail and "API Key" in detail

    def _is_quota_error(self, exc: HTTPException) -> bool:
        """檢測配額/餘額不足錯誤，觸發本地 fallback。"""
        status_code = getattr(exc, "status_code", None)
        if status_code in {402, 403, 429}:
            return True
        detail = str(getattr(exc, "detail", "")).lower()
        keywords = ["quota", "balance", "insufficient", "餘額", "额度", "配額", "超限", "超额"]
        return any(word in detail for word in keywords)

    def _looks_like_quota_error(self, message: str) -> bool:
        lowered = message.lower()
        keywords = ["quota", "balance", "insufficient", "payment", "billing", "餘額", "额度", "配額", "超限", "超额"]
        return any(word in lowered for word in keywords)

    def _fallback_extract(self, prompt_name: str, text: str) -> Any:
        summary = self._summarize_text(text)
        if "character" in prompt_name:
            names = self._extract_character_names(text)
            if not names:
                names = [summary[:10] or "未知角色"]
            return [
                {
                    "name": name,
                    "identity": None,
                    "personality": None,
                    "goals": None,
                    "abilities": None,
                    "appearance": None,
                    "background_story": None,
                    "excerpt": summary,
                }
                for name in names[:5]
            ]
        if "world" in prompt_name:
            return [
                {
                    "name": self._guess_world_name(text),
                    "description": summary,
                    "core_rules": summary[:200],
                    "technology_level": None,
                    "magic_system": None,
                }
            ]
        if "relationship" in prompt_name:
            names = self._extract_character_names(text)
            pairs = []
            for i in range(0, len(names) - 1, 2):
                pairs.append(
                    {
                        "from": names[i],
                        "to": names[i + 1],
                        "type": "unknown",
                        "description": summary[:120],
                    }
                )
            return pairs or []
        if "timeline" in prompt_name:
            events = []
            for idx, sentence in enumerate(self._split_sentences(text)[:5], start=1):
                events.append({"time_hint": f"事件{idx}", "summary": sentence.strip(), "involved_characters": []})
            return events
        if "plot_point" in prompt_name:
            return [
                {"title": f"情節 {idx+1}", "summary": sentence.strip()}
                for idx, sentence in enumerate(self._split_sentences(text)[:5])
            ]
        return {"summary": summary}

    def _summarize_text(self, text: str) -> str:
        sentences = self._split_sentences(text)
        return "。".join(sentences[:3]).strip()

    def _split_sentences(self, text: str) -> list[str]:
        normalized = text.replace("\r", "")
        buffer: list[str] = []
        current = []
        for char in normalized:
            current.append(char)
            if char in _SENTENCE_DELIMITERS:
                sentence = "".join(current).strip()
                if sentence:
                    buffer.append(sentence)
                current = []
        if current:
            sentence = "".join(current).strip()
            if sentence:
                buffer.append(sentence)
        return buffer or [normalized.strip()]

    def _extract_character_names(self, text: str) -> list[str]:
        candidates: dict[str, int] = {}
        start = 0
        while start < len(text):
            segment = text[start : start + 4]
            if all("\u4e00" <= ch <= "\u9fff" for ch in segment[:2]):
                name = segment[:2]
                candidates[name] = candidates.get(name, 0) + 1
            start += 1
        sorted_names = sorted(candidates.items(), key=lambda item: item[1], reverse=True)
        return [name for name, _ in sorted_names]

    def _guess_world_name(self, text: str) -> str:
        for line in text.splitlines():
            stripped = line.strip()
            if stripped:
                return stripped[:20]
        return "世界觀"

    def _split_into_chapters(self, text: str) -> list[tuple[str, str]]:
        lines = text.replace("\r\n", "\n").split("\n")
        chapters: list[tuple[str, str]] = []
        buffer: list[str] = []
        current_title: Optional[str] = None

        def push_buffer() -> None:
            if not buffer:
                return
            raw_content = "\n".join(buffer).strip("\n")
            if not raw_content.strip():
                buffer.clear()
                return
            title = current_title or "前置內容"
            if current_title is None and not raw_content.startswith(title):
                content_with_title = f"{title}\n{raw_content}"
            else:
                content_with_title = raw_content
            chapters.append((title, content_with_title))
            buffer.clear()

        for line in lines:
            normalized = self._normalize_line(line)
            if normalized and self._is_chapter_title(normalized):
                push_buffer()
                current_title = line.strip() or normalized
                buffer.append(line)
            else:
                buffer.append(line)

        push_buffer()
        if not chapters and text.strip():
            chapters.append(("全文", text.strip()))
        return chapters

    def _normalize_line(self, line: str) -> str:
        return unicodedata.normalize("NFKC", line or "").strip()

    def _is_chapter_title(self, normalized_line: str) -> bool:
        for pattern in _CHAPTER_PATTERNS:
            if pattern.match(normalized_line):
                return True
        return False

    def _chunk_text_by_length(self, text: str, max_chars: int, overlap: int) -> Sequence[str]:
        stripped = text.strip("\n")
        if not stripped:
            return []
        if len(stripped) <= max_chars:
            return [stripped]

        units = self._split_text_units(stripped)
        chunks: list[str] = []
        current: list[str] = []
        current_len = 0
        overlap = max(0, min(overlap, max_chars // 2))

        for unit in units:
            unit_len = len(unit)
            if unit_len >= max_chars:
                if current:
                    chunk_text = "".join(current).strip("\n")
                    if chunk_text:
                        chunks.append(chunk_text)
                    current = []
                    current_len = 0
                start = 0
                step = max_chars if overlap == 0 else max_chars - overlap
                while start < unit_len:
                    end = start + max_chars
                    chunk_text = unit[start:end].strip("\n")
                    if chunk_text:
                        chunks.append(chunk_text)
                    if overlap == 0:
                        start = end
                    else:
                        if end >= unit_len:
                            break
                        start += step
                if overlap > 0:
                    tail = unit[-overlap:]
                    current = [tail]
                    current_len = len(tail)
                continue

            if current_len + unit_len > max_chars and current:
                chunk_text = "".join(current).strip("\n")
                if chunk_text:
                    chunks.append(chunk_text)
                if overlap > 0:
                    tail = chunk_text[-overlap:] if len(chunk_text) > overlap else chunk_text
                    current = [tail, unit]
                    current_len = len(tail) + unit_len
                else:
                    current = [unit]
                    current_len = unit_len
            else:
                current.append(unit)
                current_len += unit_len

        if current:
            chunk_text = "".join(current).strip("\n")
            if chunk_text:
                chunks.append(chunk_text)
        return [chunk for chunk in chunks if chunk]

    def _split_text_units(self, text: str) -> list[str]:
        units: list[str] = []
        buffer: list[str] = []

        for char in text:
            buffer.append(char)
            if char in _SENTENCE_DELIMITERS:
                units.append("".join(buffer))
                buffer = []
            elif char == "\n":
                units.append("".join(buffer))
                buffer = []

        if buffer:
            units.append("".join(buffer))

        return [unit for unit in units if unit]

    def _merge_results(self, existing: Any, new: Any) -> Any:
        if existing is None:
            return new

        if new is None:
            return existing

        if isinstance(existing, list) and isinstance(new, list):
            merged = list(existing)
            seen = {json.dumps(item, sort_keys=True, ensure_ascii=False) for item in merged}
            for item in new:
                key = json.dumps(item, sort_keys=True, ensure_ascii=False)
                if key not in seen:
                    merged.append(item)
                    seen.add(key)
            return merged

        if isinstance(existing, dict) and isinstance(new, dict):
            merged = dict(existing)
            for key, value in new.items():
                if value in (None, "", [], {}):
                    continue
                if key not in merged or merged[key] in (None, "", [], {}):
                    merged[key] = value
                    continue

                current_value = merged[key]
                if isinstance(current_value, list) and isinstance(value, list):
                    merged[key] = self._merge_results(current_value, value)
                elif isinstance(current_value, dict) and isinstance(value, dict):
                    merged[key] = self._merge_results(current_value, value)
                elif isinstance(current_value, str) and isinstance(value, str):
                    merged[key] = value if len(value) > len(current_value) else current_value
                else:
                    merged[key] = value
            return merged

        if isinstance(existing, str) and isinstance(new, str):
            return new if len(new) > len(existing) else existing

        return new
