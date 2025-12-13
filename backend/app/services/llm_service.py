from __future__ import annotations

import asyncio
import importlib
import logging
import os
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx
from fastapi import HTTPException, status
from openai import APIConnectionError, APITimeoutError, AsyncOpenAI, InternalServerError

from ..core.config import settings
from ..repositories.llm_config_repository import LLMConfigRepository
from ..repositories.system_config_repository import SystemConfigRepository
from ..repositories.user_repository import UserRepository
from ..services.admin_setting_service import AdminSettingService
from ..services.prompt_service import PromptService
from ..services.token_meter_service import TokenMeterService
from ..services.usage_service import UsageService
from ..utils.llm_tool import ChatMessage, LLMClient
from ..schemas.token_meter import TokenEstimateRequest

logger = logging.getLogger(__name__)

try:  # pragma: no cover - 运行环境未安装时兼容
    from ollama import AsyncClient as OllamaAsyncClient
except ImportError:  # pragma: no cover - Ollama 为可选依赖
    OllamaAsyncClient = None


class LLMService:
    """封装与大模型交互的所有逻辑，包括配额控制与配置选择。"""

    def __init__(self, session):
        self.session = session
        self.llm_repo = LLMConfigRepository(session)
        self.system_config_repo = SystemConfigRepository(session)
        self.user_repo = UserRepository(session)
        self.admin_setting_service = AdminSettingService(session)
        self.usage_service = UsageService(session)
        self.token_meter_service = TokenMeterService(session)
        self._embedding_dimensions: Dict[str, int] = {}
        self._local_embedder_models: Dict[str, Any] = {}
        self._sentence_transformer_cls = None
        self._hf_cache_prepared = False
        self._last_usage_meta: Optional[Dict[str, Any]] = None

    @staticmethod
    def _normalize_url(value: Optional[Any]) -> Optional[str]:
        if value is None:
            return None
        if isinstance(value, str):
            return value
        return str(value)

    def _extract_flow_override(
        self,
        overrides: Optional[List[dict]],
        flow: Optional[str],
    ) -> Optional[Dict[str, Optional[str]]]:
        if not flow or not overrides:
            return None
        for entry in overrides:
            if not entry:
                continue
            candidate_flow = entry.get("flow") if isinstance(entry, dict) else getattr(entry, "flow", None)
            if candidate_flow != flow:
                continue
            if isinstance(entry, dict):
                provider = entry.get("provider")
                base_url = entry.get("base_url")
                model = entry.get("model")
                api_key = entry.get("api_key")
            else:
                provider = getattr(entry, "provider", None)
                base_url = getattr(entry, "base_url", None)
                model = getattr(entry, "model", None)
                api_key = getattr(entry, "api_key", None)
            return {
                "flow": flow,
                "provider": provider,
                "base_url": self._normalize_url(base_url),
                "model": model,
                "api_key": api_key,
            }
        return None

    async def get_llm_response(
        self,
        system_prompt: str,
        conversation_history: List[Dict[str, str]],
        *,
        temperature: float = 0.7,
        top_p: Optional[float] = None,
        max_tokens: Optional[int] = None,
        user_id: Optional[int] = None,
        timeout: float = 300.0,
        response_format: Optional[str] = "json_object",
        project_id: Optional[str] = None,
        chapter_id: Optional[int] = None,
        meter_metadata: Optional[Dict[str, Any]] = None,
        flow: Optional[str] = None,
        llm_override: Optional[Dict[str, Any]] = None,
        return_usage: bool = False,
    ) -> str | tuple[str, Optional[Dict[str, Any]]]:
        messages = [{"role": "system", "content": system_prompt}, *conversation_history]
        return await self._stream_and_collect(
            messages,
            temperature=temperature,
            top_p=top_p,
            max_tokens=max_tokens,
            user_id=user_id,
            timeout=timeout,
            response_format=response_format,
            project_id=project_id,
            chapter_id=chapter_id,
            meter_metadata=meter_metadata,
            flow=flow,
            llm_override=llm_override,
            return_usage=return_usage,
        )

    async def get_summary(
        self,
        chapter_content: str,
        *,
        temperature: float = 0.2,
        user_id: Optional[int] = None,
        timeout: float = 180.0,
        system_prompt: Optional[str] = None,
    ) -> str:
        if not system_prompt:
            prompt_service = PromptService(self.session)
            system_prompt = await prompt_service.get_prompt("extraction")
        if not system_prompt:
            logger.error("未配置名为 'extraction' 的摘要提示词，无法生成章节摘要")
            raise HTTPException(status_code=500, detail="未配置摘要提示词，请联系管理员配置 'extraction' 提示词")
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": chapter_content},
        ]
        return await self._stream_and_collect(
            messages,
            temperature=temperature,
            top_p=None,
            max_tokens=None,
            user_id=user_id,
            timeout=timeout,
            flow="extraction",
        )

    async def _stream_and_collect(
        self,
        messages: List[Dict[str, str]],
        *,
        temperature: float,
        top_p: Optional[float],
        max_tokens: Optional[int],
        user_id: Optional[int],
        timeout: float,
        response_format: Optional[str] = None,
        project_id: Optional[str] = None,
        chapter_id: Optional[int] = None,
        meter_metadata: Optional[Dict[str, Any]] = None,
        flow: Optional[str] = None,
        llm_override: Optional[Dict[str, Any]] = None,
        return_usage: bool = False,
    ) -> str | tuple[str, Optional[Dict[str, Any]]]:
        config = await self._resolve_llm_config(user_id, override=llm_override, flow=flow)
        client = LLMClient(api_key=config["api_key"], base_url=config.get("base_url"))

        chat_messages = [ChatMessage(role=msg["role"], content=msg["content"]) for msg in messages]

        full_response = ""
        finish_reason = None

        logger.info(
            "Streaming LLM response: model=%s user_id=%s messages=%d",
            config.get("model"),
            user_id,
            len(messages),
        )

        async def _stream_call():
            nonlocal full_response, finish_reason
            async for part in client.stream_chat(
                messages=chat_messages,
                model=config.get("model"),
                temperature=temperature,
                top_p=top_p,
                max_tokens=max_tokens,
                timeout=int(timeout),
                response_format=response_format,
            ):
                if part.get("content"):
                    full_response += part["content"]
                if part.get("finish_reason"):
                    finish_reason = part["finish_reason"]

        async def _non_stream_call():
            nonlocal full_response, finish_reason
            result = await client.chat_once(
                messages=chat_messages,
                model=config.get("model"),
                temperature=temperature,
                top_p=top_p,
                max_tokens=max_tokens,
                timeout=int(timeout),
                response_format=response_format,
            )
            full_response = result.get("content") or ""
            finish_reason = result.get("finish_reason")

        max_attempts = 3
        attempt = 1
        while True:
            try:
                try:
                    await _stream_call()
                except RuntimeError as exc:
                    # 常見於 http/asyncio 異常："readexactly() called while another coroutine is already waiting..."
                    detail = str(exc)
                    logger.warning("流式響應出現 RuntimeError，降級為非流式呼叫: %s", detail)
                    await _non_stream_call()
                break
            except InternalServerError as exc:
                detail = "AI 服务内部错误，请稍后重试"
                response = getattr(exc, "response", None)
                if response is not None:
                    try:
                        payload = response.json()
                        error_data = payload.get("error", {}) if isinstance(payload, dict) else {}
                        detail = error_data.get("message_zh") or error_data.get("message") or detail
                    except Exception:
                        detail = str(exc) or detail
                else:
                    detail = str(exc) or detail
                if attempt >= max_attempts:
                    logger.error(
                        "LLM stream internal error (final): model=%s user_id=%s detail=%s",
                        config.get("model"),
                        user_id,
                        detail,
                        exc_info=exc,
                    )
                    raise HTTPException(status_code=503, detail=detail)
                logger.warning(
                    "LLM stream internal error，重試中 attempt=%s/%s detail=%s",
                    attempt,
                    max_attempts,
                    detail,
                )
                await asyncio.sleep(attempt)
                attempt += 1
            except (httpx.RemoteProtocolError, httpx.ReadTimeout, APIConnectionError, APITimeoutError) as exc:
                if isinstance(exc, httpx.RemoteProtocolError):
                    detail = "AI 服务连接被意外中断，请稍后重试"
                elif isinstance(exc, (httpx.ReadTimeout, APITimeoutError)):
                    detail = "AI 服务响应超时，请稍后重试"
                else:
                    detail = "无法连接到 AI 服务，请稍后重试"
                if attempt >= max_attempts:
                    logger.error(
                        "LLM stream failed (final): model=%s user_id=%s detail=%s",
                        config.get("model"),
                        user_id,
                        detail,
                        exc_info=exc,
                    )
                    raise HTTPException(status_code=503, detail=detail) from exc
                logger.warning(
                    "LLM stream failed，重試中 attempt=%s/%s detail=%s",
                    attempt,
                    max_attempts,
                    detail,
                )
                await asyncio.sleep(attempt)
                attempt += 1

        logger.debug(
            "LLM response collected: model=%s user_id=%s finish_reason=%s preview=%s",
            config.get("model"),
            user_id,
            finish_reason,
            full_response[:500],
        )

        if finish_reason == "length":
            logger.warning(
                "LLM response truncated: model=%s user_id=%s response_length=%d",
                config.get("model"),
                user_id,
                len(full_response),
            )
            raise HTTPException(
                status_code=500,
                detail=f"AI 响应因长度限制被截断（已生成 {len(full_response)} 字符），请缩短输入内容或调整模型参数"
            )

        if not full_response:
            logger.error(
                "LLM returned empty response: model=%s user_id=%s finish_reason=%s",
                config.get("model"),
                user_id,
                finish_reason,
            )
            raise HTTPException(
                status_code=500,
                detail=f"AI 未返回有效内容（结束原因: {finish_reason or '未知'}），请稍后重试或联系管理员"
            )

        await self.usage_service.increment("api_request_count")
        logger.info(
            "LLM response success: model=%s user_id=%s chars=%d",
            config.get("model"),
            user_id,
            len(full_response),
        )
        await self._record_token_usage(
            project_id=project_id,
            chapter_id=chapter_id,
            provider=None,
            model=config.get("model"),
            messages=messages,
            response_text=full_response,
            metadata=meter_metadata,
            flow=flow,
        )
        usage_meta = getattr(self, "_last_usage_meta", None)
        if return_usage:
            return full_response, usage_meta
        return full_response

    async def _record_token_usage(
        self,
        *,
        project_id: Optional[str],
        chapter_id: Optional[int],
        provider: Optional[str],
        model: Optional[str],
        messages: List[Dict[str, str]],
        response_text: str,
        metadata: Optional[Dict[str, Any]],
        flow: Optional[str] = None,
    ) -> None:
        prompt_chars = sum(len(message.get("content") or "") for message in messages)
        completion_words = len(response_text.split())
        payload = TokenEstimateRequest(
            project_id=project_id,
            chapter_id=chapter_id,
            provider=provider,
            model=model or settings.openai_model_name,
            prompt_chars=prompt_chars,
            context_chars=[],
            persona_overhead_tokens=0,
            expected_output_words=max(completion_words, 1),
        )
        meta = dict(metadata or {})
        if flow and "flow" not in meta:
            meta["flow"] = flow
        meta.setdefault("stage", meta.get("flow") or "writer")
        try:
            estimate = await self.token_meter_service.estimate_cost(payload)
            record = None
            if settings.enable_token_meter and project_id:
                record = await self.token_meter_service.record_usage(
                    project_id=project_id,
                    chapter_id=chapter_id,
                    provider=provider,
                    model=estimate.model,
                    prompt_tokens=estimate.prompt_tokens,
                    completion_tokens=estimate.completion_tokens,
                    context_tokens=estimate.context_tokens,
                    cost_override=estimate.cost,
                    metadata={
                        **meta,
                        "total_tokens": estimate.total_tokens,
                        "cost": estimate.cost,
                        "flow": meta.get("flow"),
                    },
                )
            self._last_usage_meta = {
                "model": estimate.model,
                "provider": provider,
                "prompt_tokens": estimate.prompt_tokens,
                "context_tokens": estimate.context_tokens,
                "completion_tokens": estimate.completion_tokens,
                "total_tokens": estimate.total_tokens,
                "cost": estimate.cost,
                "currency": estimate.currency,
                "stage": meta.get("stage"),
                "flow": meta.get("flow"),
                "record_id": getattr(record, "id", None) if record else None,
            }
            try:
                self._last_usage_meta["budget"] = estimate.budget.model_dump() if estimate.budget else None
                self._last_usage_meta["warnings"] = estimate.warnings
            except Exception:
                pass
        except HTTPException as exc:
            logger.debug("TokenMeter 記錄失敗: %s", exc.detail)
        except Exception as exc:
            logger.debug("TokenMeter 記錄失敗: %s", exc)

    @property
    def last_usage(self) -> Optional[Dict[str, Any]]:
        """最近一次 LLM 調用的用量統計。"""
        return self._last_usage_meta

    async def _resolve_llm_config(
        self,
        user_id: Optional[int],
        override: Optional[Dict[str, Optional[str]]] = None,
        flow: Optional[str] = None,
    ) -> Dict[str, Optional[str]]:
        override = override or {}
        flow_override = self._extract_flow_override(override.get("flow_overrides"), flow)

        api_key = override.get("api_key") or override.get("llm_provider_api_key")
        base_url = self._normalize_url(override.get("base_url") or override.get("llm_provider_url"))
        model = override.get("model") or override.get("llm_provider_model")
        # 指定本地模式時可以透過 override 標記
        use_local = bool(override.get("use_local")) if override is not None else False

        if flow_override:
            api_key = api_key or flow_override.get("api_key")
            base_url = base_url or flow_override.get("base_url")
            model = model or flow_override.get("model")

        user_config = await self.llm_repo.get_by_user(user_id) if user_id else None
        if flow and user_config and getattr(user_config, "flow_overrides", None):
            user_flow_override = self._extract_flow_override(user_config.flow_overrides, flow)
            if user_flow_override:
                api_key = api_key or user_flow_override.get("api_key")
                base_url = base_url or user_flow_override.get("base_url")
                model = model or user_flow_override.get("model")

        if user_config and not api_key and user_config.llm_provider_api_key:
            api_key = user_config.llm_provider_api_key
            base_url = base_url or self._normalize_url(user_config.llm_provider_url)
            model = model or user_config.llm_provider_model

        if not api_key:
            api_key = await self._get_config_value("llm.api_key")
        if not base_url:
            base_url = self._normalize_url(await self._get_config_value("llm.base_url"))
        if not model:
            model = await self._get_config_value("llm.model")

        is_local_endpoint = use_local or self._is_local_endpoint(base_url)

        # 本地端點不做每日限額與 API Key 強制要求，防止誤報 429
        if user_id and not is_local_endpoint:
            await self._enforce_daily_limit(user_id)

        if not api_key:
            if is_local_endpoint:
                api_key = "local-placeholder"
            else:
                logger.error("未配置默认 LLM API Key，且用户 %s 未设置自定义 API Key", user_id)
                raise HTTPException(
                    status_code=500,
                    detail="未配置默认 LLM API Key，请联系管理员配置系统默认 API Key 或在个人设置中配置自定义 API Key"
                )

        return {"api_key": api_key, "base_url": base_url, "model": model}

    async def _resolve_embedding_config(
        self,
        user_id: Optional[int],
        override: Optional[Dict[str, Optional[str]]] = None,
    ) -> Dict[str, Optional[str]]:
        override = override or {}
        provider_override_raw = override.get("embedding_provider")
        provider_override = provider_override_raw.lower() if provider_override_raw else None
        if provider_override == "system":
            provider_override = None

        base_url_override = self._normalize_url(override.get("embedding_base_url"))
        api_key_override = override.get("embedding_api_key")
        model_override = override.get("embedding_model")

        user_config = await self.llm_repo.get_by_user(user_id) if user_id else None
        user_provider = None
        if user_config and user_config.embedding_provider and user_config.embedding_provider.lower() != "system":
            user_provider = user_config.embedding_provider.lower()

        system_provider_raw = await self._get_config_value("embedding.provider")
        system_provider = system_provider_raw.lower() if system_provider_raw else None

        provider = (provider_override or user_provider or system_provider or "openai").lower()

        base_url: Optional[str] = None
        api_key: Optional[str] = None
        model: Optional[str] = None

        if provider == "ollama":
            base_url = (
                base_url_override
                or self._normalize_url(getattr(user_config, "embedding_base_url", None))
                or self._normalize_url(await self._get_config_value("ollama.embedding_base_url"))
                or self._normalize_url(await self._get_config_value("embedding.base_url"))
                or "http://127.0.0.1:11434"
            )
            model = (
                model_override
                or (getattr(user_config, "embedding_model", None) if user_config else None)
                or await self._get_config_value("ollama.embedding_model")
                or "nomic-embed-text:latest"
            )
        elif provider == "bge_local":
            base_url = None
            api_key = None
            raw_model = (
                model_override
                or (getattr(user_config, "embedding_model", None) if user_config else None)
                or await self._get_config_value("local.embedding_model")
                or settings.local_embedding_model
            )
            model = settings.resolve_model_path(raw_model)
        else:
            base_url = (
                base_url_override
                or self._normalize_url(getattr(user_config, "embedding_base_url", None))
                or self._normalize_url(await self._get_config_value("embedding.base_url"))
            )
            if provider == "deepseek":
                if not base_url:
                    base_url = "https://api.deepseek.com"
                elif base_url.rstrip("/").endswith("/v1"):
                    base_url = base_url.rstrip("/")[:-3]
            elif provider == "siliconflow":
                if not base_url:
                    base_url = "https://api.siliconflow.cn/v1"
                else:
                    trimmed = base_url.rstrip("/")
                    if trimmed.endswith("/embeddings"):
                        trimmed = trimmed[: -len("/embeddings")]
                    if not trimmed.endswith("/v1"):
                        trimmed = f"{trimmed}/v1"
                    base_url = trimmed
            api_key = (
                api_key_override
                or (getattr(user_config, "embedding_api_key", None) if user_config else None)
                or await self._get_config_value("embedding.api_key")
            )
            if not api_key:
                fallback = await self._resolve_llm_config(user_id, override=override)
                api_key = fallback["api_key"]
                if not base_url:
                    base_url = self._normalize_url(fallback.get("base_url"))
            model = (
                model_override
                or (getattr(user_config, "embedding_model", None) if user_config else None)
                or await self._get_config_value("embedding.model")
                or "text-embedding-3-large"
            )

        return {
            "provider": provider,
            "base_url": base_url,
            "api_key": api_key,
            "model": model,
        }

    async def test_llm_connection(
        self,
        user_id: Optional[int],
        override: Optional[Dict[str, Optional[str]]] = None,
    ) -> Dict[str, Optional[str]]:
        config = await self._resolve_llm_config(user_id, override=override)
        api_key = config.get("api_key")
        if not api_key:
            raise HTTPException(status_code=400, detail="未找到有效的 API Key，請在系統或個人設定中填寫")

        model = config.get("model") or "gpt-3.5-turbo"
        base_url = self._normalize_url(config.get("base_url"))
        client = AsyncOpenAI(api_key=api_key, base_url=base_url or None)

        try:
            response = await client.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a connection tester."},
                    {"role": "user", "content": "Please reply with OK."},
                ],
                max_tokens=4,
            )
        except Exception as exc:
            logger.error("LLM 連線測試失敗: %s", exc, exc_info=True)
            raise HTTPException(status_code=400, detail=f"無法連線：{exc}") from exc

        content = ""
        if response.choices:
            message = response.choices[0].message
            content = (message.content or "").strip() if message else ""

        return {
            "status": "ok",
            "model": model,
            "base_url": base_url,
            "preview": content,
        }

    async def test_embedding_connection(
        self,
        user_id: Optional[int],
        override: Optional[Dict[str, Optional[str]]] = None,
    ) -> Dict[str, Optional[str]]:
        config = await self._resolve_embedding_config(user_id, override=override)
        provider = config.get("provider") or "openai"
        model = config.get("model")
        base_url = self._normalize_url(config.get("base_url"))

        sample_text = "ping"

        try:
            if provider == "ollama":
                if OllamaAsyncClient is None:
                    raise HTTPException(status_code=400, detail="未安裝 Ollama 客戶端，無法測試本地嵌入模型")
                host = base_url or "http://127.0.0.1:11434"
                client = OllamaAsyncClient(host=host)
                response = await client.embeddings(model=model, prompt=sample_text)
                if isinstance(response, dict):
                    embedding = response.get("embedding")
                else:  # pragma: no cover - Ollama 回傳類型
                    embedding = getattr(response, "embedding", None)
                if not embedding:
                    raise RuntimeError("嵌入模型返回空向量")
            elif provider == "bge_local":
                if not model:
                    raise HTTPException(status_code=400, detail="未指定本地嵌入模型路徑")
                embedding = await self._embed_with_local_bge(sample_text, model)
                if not embedding:
                    raise RuntimeError("本地 BGE 嵌入返回空向量")
            else:
                api_key = config.get("api_key")
                if not api_key:
                    raise HTTPException(status_code=400, detail="未找到嵌入模型 API Key，請在設定中填寫")
                client = AsyncOpenAI(
                    api_key=api_key,
                    base_url=base_url or None,
                    timeout=int(os.getenv("OPENAI_TIMEOUT", "120")),
                )
                response = await client.embeddings.create(model=model, input=sample_text)
                if not response.data:
                    raise RuntimeError("嵌入服務返回空數據")
                embedding = response.data[0].embedding
        except HTTPException:
            raise
        except Exception as exc:
            logger.error(
                "嵌入模型連線測試失敗: provider=%s model=%s base_url=%s user_id=%s error=%s",
                provider,
                model,
                base_url,
                user_id,
                exc,
                exc_info=True,
            )
            raise HTTPException(status_code=400, detail=f"無法連線嵌入服務：{exc}") from exc

        dimension = len(embedding) if embedding else None
        if dimension:
            self._embedding_dimensions[model] = dimension

        return {
            "status": "ok",
            "provider": provider,
            "model": model,
            "base_url": base_url,
            "dimension": dimension,
        }

    async def get_embedding(
        self,
        text: str,
        *,
        user_id: Optional[int] = None,
        model: Optional[str] = None,
    ) -> List[float]:
        """生成文本向量，用于章节 RAG 检索，支持外部服务与本地 Ollama。"""
        config = await self._resolve_embedding_config(user_id)
        provider = (config.get("provider") or "openai").lower()
        base_url = self._normalize_url(config.get("base_url"))
        api_key = config.get("api_key")
        target_model = model or config.get("model")

        if not target_model:
            logger.error("未确定嵌入模型名称: provider=%s user_id=%s", provider, user_id)
            raise HTTPException(status_code=500, detail="未配置嵌入模型名稱，請在設定中補充")

        if provider == "ollama":
            if OllamaAsyncClient is None:
                logger.error("未安装 ollama 依赖，无法调用本地嵌入模型。")
                raise HTTPException(status_code=500, detail="缺少 Ollama 依赖，请先安装 ollama 包。")

            host = base_url or "http://127.0.0.1:11434"
            client = OllamaAsyncClient(host=host)
            try:
                response = await client.embeddings(model=target_model, prompt=text)
            except Exception as exc:  # pragma: no cover - 本地服务调用失败
                logger.error(
                    "Ollama 嵌入请求失败: model=%s base_url=%s error=%s",
                    target_model,
                    host,
                    exc,
                    exc_info=True,
                )
                return []
            if isinstance(response, dict):
                embedding = response.get("embedding")
            else:  # pragma: no cover - Ollama 回傳類型
                embedding = getattr(response, "embedding", None)
            if not embedding:
                logger.warning("Ollama 返回空向量: model=%s base_url=%s", target_model, host)
                return []
        elif provider == "bge_local":
            embedding = await self._embed_with_local_bge(text, target_model)
        else:
            if not api_key:
                logger.error("未找到嵌入模型的 API Key，请检查 embedding.api_key 或个人设置中的配置。")
                raise HTTPException(status_code=500, detail="未配置嵌入模型 API Key，请在个人设置或系统设置中补充")

            client = AsyncOpenAI(
                api_key=api_key,
                base_url=base_url or None,
                timeout=int(os.getenv("OPENAI_TIMEOUT", "120")),
            )
            try:
                response = await client.embeddings.create(input=text, model=target_model)
            except Exception as exc:  # pragma: no cover - 网络或鉴权失败
                logger.error(
                    "嵌入请求失败: provider=%s model=%s base_url=%s user_id=%s error=%s",
                    provider,
                    target_model,
                    base_url,
                    user_id,
                    exc,
                    exc_info=True,
                )
                return []
            if not response.data:
                logger.warning("嵌入请求返回空数据: provider=%s model=%s user_id=%s", provider, target_model, user_id)
                return []
            embedding = response.data[0].embedding

        if not isinstance(embedding, list):
            embedding = list(embedding)

        dimension = len(embedding)
        if not dimension:
            vector_size_str = await self._get_config_value("embedding.model_vector_size")
            if vector_size_str:
                dimension = int(vector_size_str)
        if dimension:
            self._embedding_dimensions[target_model] = dimension
        return embedding

    async def _embed_with_local_bge(self, text: str, model_name: str) -> List[float]:
        embedder = self._get_local_embedder(model_name)
        loop = asyncio.get_running_loop()

        def _encode() -> List[float]:
            result = embedder.encode(text, normalize_embeddings=True)
            if hasattr(result, "tolist"):
                result = result.tolist()
            return list(result)

        return await loop.run_in_executor(None, _encode)

    def _get_local_embedder(self, model_name: str):
        cached = self._local_embedder_models.get(model_name)
        if cached is not None:
            return cached

        self._prepare_hf_cache_dir()
        if self._sentence_transformer_cls is None:
            try:
                module = importlib.import_module("sentence_transformers")
            except ImportError:
                logger.error("缺少 sentence-transformers 依赖，无法加载本地嵌入模型。")
                raise HTTPException(status_code=500, detail="缺少 sentence-transformers 依赖，請先安裝對應套件。")
            cls = getattr(module, "SentenceTransformer", None)
            if cls is None:
                logger.error("sentence-transformers 模块缺少 SentenceTransformer 类。")
                raise HTTPException(status_code=500, detail="sentence-transformers 模組不完整，請檢查安裝。")
            self._sentence_transformer_cls = cls

        try:
            embedder = self._sentence_transformer_cls(model_name, device="cpu")
        except Exception as exc:  # pragma: no cover - 模型加载失败记录日志
            logger.error("加载本地嵌入模型失败: model=%s error=%s", model_name, exc, exc_info=True)
            raise HTTPException(status_code=500, detail=f"載入本地嵌入模型失敗：{exc}")

        self._local_embedder_models[model_name] = embedder
        return embedder

    def _prepare_hf_cache_dir(self) -> None:
        if self._hf_cache_prepared:
            return
        cache_root = Path(os.getenv("HF_HOME") or "/tmp/hf-cache")
        try:
            cache_root.mkdir(parents=True, exist_ok=True)
            hub_cache = cache_root / "hub"
            transformers_cache = cache_root / "transformers"
            hub_cache.mkdir(parents=True, exist_ok=True)
            transformers_cache.mkdir(parents=True, exist_ok=True)
            os.environ["HF_HOME"] = str(cache_root)
            os.environ["HF_HUB_CACHE"] = str(hub_cache)
            os.environ["HUGGINGFACE_HUB_CACHE"] = str(hub_cache)
            os.environ["TRANSFORMERS_CACHE"] = str(transformers_cache)
        except Exception as exc:  # pragma: no cover - cache directory issues
            logger.warning("無法建立 HuggingFace 緩存目錄: %s", exc)
        finally:
            self._hf_cache_prepared = True

    async def get_rerank_config(
        self,
        user_id: Optional[int],
        override: Optional[Dict[str, Optional[str]]] = None,
    ) -> Dict[str, Optional[str]]:
        """解析重排序配置，支持用户覆盖与系统默认。"""
        config = await self._resolve_rerank_config(user_id, override=override)
        provider = config.get("provider")
        if provider:
            config["provider"] = provider.lower()
        return config

    async def _resolve_rerank_config(
        self,
        user_id: Optional[int],
        override: Optional[Dict[str, Optional[str]]] = None,
    ) -> Dict[str, Optional[str]]:
        def _normalize_model(model: Optional[str]) -> Optional[str]:
            if not model:
                return model
            if model.startswith(("~", "/", ".")) or "/" in model:
                return settings.resolve_model_path(model)
            return model

        override = override or {}
        provider_override = override.get("rerank_provider")
        model_override = override.get("rerank_model")
        if provider_override:
            return {
                "provider": provider_override,
                "model": _normalize_model(model_override),
            }

        user_config = await self.llm_repo.get_by_user(user_id) if user_id else None
        if user_config and getattr(user_config, "rerank_provider", None):
            return {
                "provider": user_config.rerank_provider,
                "model": _normalize_model(user_config.rerank_model or settings.rerank_model),
            }

        provider = settings.rerank_provider.lower() if settings.rerank_provider else None
        return {
            "provider": provider,
            "model": _normalize_model(settings.rerank_model),
        }

    async def get_embedding_dimension(self, model: Optional[str] = None) -> Optional[int]:
        """获取嵌入向量维度，优先返回缓存结果，其次读取配置。"""
        provider = await self._get_config_value("embedding.provider") or "openai"
        if provider == "ollama":
            default_model = await self._get_config_value("ollama.embedding_model") or "nomic-embed-text:latest"
        elif provider == "bge_local":
            default_model = (
                await self._get_config_value("local.embedding_model")
                or settings.local_embedding_model_path
            )
        else:
            default_model = await self._get_config_value("embedding.model") or "text-embedding-3-large"
        target_model = model or default_model
        if target_model in self._embedding_dimensions:
            return self._embedding_dimensions[target_model]
        vector_size_str = await self._get_config_value("embedding.model_vector_size")
        return int(vector_size_str) if vector_size_str else None

    @staticmethod
    def _is_local_endpoint(base_url: Optional[str]) -> bool:
        """判斷 LLM 端點是否為本地服務，用於略過日額限制與必填金鑰檢查。"""
        if not base_url:
            return False
        lowered = base_url.lower()
        return any(marker in lowered for marker in ("127.0.0.1", "localhost", "0.0.0.0", "::1"))

    async def _enforce_daily_limit(self, user_id: int) -> None:
        limit_str = await self.admin_setting_service.get("daily_request_limit", "100")
        limit = int(limit_str or 10)
        used = await self.user_repo.get_daily_request(user_id)
        if used >= limit:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="今日请求次数已达上限，请明日再试或设置自定义 API Key。",
            )
        await self.user_repo.increment_daily_request(user_id)
        await self.session.commit()

    async def _get_config_value(self, key: str) -> Optional[str]:
        record = await self.system_config_repo.get_by_key(key)
        if record:
            return record.value
        # 兼容环境变量，首次迁移时无需立即写入数据库
        env_key = key.upper().replace(".", "_")
        return os.getenv(env_key)
