from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Optional, List, Tuple
from copy import deepcopy
from dataclasses import asdict, is_dataclass
import logging
import json
import time
import hashlib
from sqlalchemy.ext.asyncio import AsyncSession

from ..schemas.story_engine import (
    OutlineRequest,
    OutlineResponse,
    ChapterRequest,
    ChapterResponse,
    PolishRequest,
    PolishResponse,
    WorldbuildRequest,
    WorldbuildResponse,
    BrainstormRequest,
    BrainstormResponse,
    BrainstormIdea,
    EvalRequest,
    EvalResponse,
    OutlineNode,
    DebugPayloadResponse,
    StoryEngineGenerationSettings,
    ContextMergeSettings,
    StoryEnginePayload,
    StoryEnginePayloadV3,
)
from ..schemas.rag import RagSearchHit, RagSearchDebug, RAGSearchRequest
from ..schemas.worldbook import WorldbookContextResponse
from .worldbook_service import WorldbookService
from .llm_service import LLMService
from ..utils.toon_codec import toon_encode_worldbook_entities
from ..core.config import settings
from ..services.story_rag_service import get_default_story_rag_service
from ..services.story_engine import build_story_engine_payload
from .rag.author_orchestrator_v2 import AuthorOrchestratorV2Service
from .story_engine.story_auto_rag_service import StoryAutoRagService
from .story_engine.story_debug_glue import build_debug_snapshot
from .prompt_engine.payload_v3_nextgen_builder_v1 import build_payload_v3_next, dump_payload_v3_with_extras

logger = logging.getLogger(__name__)


class StoryEngineService:
    """占位：組合 Prompt/RAG/Worldbook 後產生大綱/章節/潤稿等。"""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.worldbook_service = WorldbookService(session)
        self.llm_service = LLMService(session)
        self.story_rag_service = get_default_story_rag_service()
        self.auto_rag_service = StoryAutoRagService(
            AuthorOrchestratorV2Service(rag_engine=self.story_rag_service.rag_engine)
        )
        self.llm_model = settings.story_engine_model
        self.temperature = settings.story_engine_temperature
        self.max_tokens = settings.story_engine_max_tokens
        self.top_p = 0.9
        # Request-scope payload cache (always reset when service is reinstantiated)

    def _resolve_generation_settings(
        self, overrides: Optional[StoryEngineGenerationSettings]
    ) -> StoryEngineGenerationSettings:
        base = StoryEngineGenerationSettings(
            model=self.llm_model,
            temperature=self.temperature,
            top_p=self.top_p,
            max_tokens=self.max_tokens,
        )
        if overrides is None:
            return base
        merged = {
            **base.model_dump(),
            **overrides.model_dump(exclude_unset=True, exclude_none=True),
        }
        return StoryEngineGenerationSettings(**merged)

    async def generate_outline(self, payload: OutlineRequest) -> OutlineResponse:
        raw_ctx = await self.worldbook_service.get_context(
            project_id=payload.project_id, novel_id=payload.novel_id, chapter_id=None
        )
        context_obj = WorldbookContextResponse.parse_obj(raw_ctx)
        vector_rag_snippets, rag_hits, rag_debug = await self._build_vector_rag_snippets(payload)
        rag_snippets = vector_rag_snippets
        generation_settings = self._resolve_generation_settings(payload.generation_settings)
        merge_settings = ContextMergeSettings(rag_top_n=payload.rag_top_k or 5)
        outline_story_context: Dict[str, Any] = {
            "mode": "outline",
            "idea": payload.idea,
            "target_lang": payload.target_lang,
            "meta": payload.meta or {},
        }
        if context_obj.novel_memory:
            outline_story_context["novel_memory"] = context_obj.novel_memory.model_dump()
        payload_v2 = build_story_engine_payload(
            project_id=payload.project_id or "unknown",
            novel_id=payload.novel_id,
            chapter_id=None,
            request_meta=payload.meta,
            world_context=context_obj,
            rag_hits=rag_hits,
            generation_settings=generation_settings,
            story_context=outline_story_context,
            merge_settings=merge_settings,
        )

        llm_payload = {
            "task": "outline",
            "input": {
                "idea": payload.idea,
                "chapter_brief": None,
                "style_prefs": payload.style_prefs.model_dump() if payload.style_prefs else None,
            },
            "context": {
                "world_entities_toon": toon_encode_worldbook_entities(
                    [e.model_dump() for e in context_obj.world_entities], "world_entities"
                )
                if context_obj.world_entities
                else "",
                "characters_toon": toon_encode_worldbook_entities(
                    [e.model_dump() for e in context_obj.characters], "characters"
                )
                if context_obj.characters
                else "",
                "rag_snippets": rag_snippets,
                "vector_rag_snippets": vector_rag_snippets,
            },
        }
        llm_payload["generation_settings"] = generation_settings.model_dump()

        outline_nodes: List[OutlineNode] = []
        meta_extra: Dict[str, Any] = {"llm_fallback": False, "llm_error": None}
        now = datetime.utcnow()
        payload_debug: Optional[Dict[str, Any]] = None

        try:
            messages = self._build_outline_prompt(payload, context_obj, rag_snippets)
            payload_debug = self._build_payload_debug(
                system_prompt=messages[0]["content"] if messages else None,
                user_prompt=messages[1]["content"] if len(messages) > 1 else None,
                meta_prompt=None,
                llm_payload=llm_payload,
                rag_snippets=rag_snippets,
                debug_off=not self._is_payload_debug_enabled(payload),
                generation_settings=generation_settings,
            )
            llm_response, usage = await self.llm_service.get_llm_response(
                system_prompt=messages[0]["content"],
                conversation_history=messages[1:],
                temperature=generation_settings.temperature,
                top_p=generation_settings.top_p,
                max_tokens=generation_settings.max_tokens,
                user_id=None,
                timeout=240.0,
                response_format="json_object",
                project_id=payload.project_id,
                chapter_id=None,
                meter_metadata={"flow": "story_outline"},
                flow="story_outline",
                llm_override={"model": generation_settings.model or self.llm_model, "max_tokens": generation_settings.max_tokens},
                return_usage=True,
            )
            try:
                parsed = json.loads(llm_response)
                if isinstance(parsed, list):
                    outline_nodes = [OutlineNode(**node) for node in parsed]
            except Exception:
                outline_nodes = []
            meta_extra["llm_model_used"] = self.llm_model
            meta_extra["usage"] = usage
        except Exception as exc:
            outline_nodes = [
                OutlineNode(id="act1", title="Act I", summary="主角觉醒，发现秘密"),
                OutlineNode(id="act2", title="Act II", summary="训练与试炼，遭遇阴谋"),
                OutlineNode(id="act3", title="Act III", summary="真相揭晓，决战"),
            ]
            meta_extra["llm_fallback"] = True
            meta_extra["llm_error"] = str(exc)

        return OutlineResponse(
            outline_id="mock-outline-id",
            outline=outline_nodes,
            created_at=now,
            meta={
                "model": meta_extra.get("llm_model_used", generation_settings.model or self.llm_model),
                "temperature": generation_settings.temperature,
                "top_p": generation_settings.top_p,
                "max_tokens": generation_settings.max_tokens,
                "debug": True,
                "input": payload.model_dump(),
                "world_context_used": True,
                "world_characters_count": len(context_obj.characters),
                "llm_payload_preview": llm_payload,
                "llm_fallback": meta_extra.get("llm_fallback", False),
                "llm_error": meta_extra.get("llm_error"),
                **meta_extra,
            },
            rag_hits=rag_hits,
            rag_debug=rag_debug,
            payload_debug=payload_debug,
            payload_v2=payload_v2,
            generation_settings=generation_settings,
        )

    async def _build_chapter_payloads(
        self, payload: ChapterRequest
    ) -> Tuple[
        WorldbookContextResponse,
        List[Dict[str, Any]],
        List[Dict[str, Any]],
        List[RagSearchHit],
        Optional[RagSearchDebug],
        StoryEnginePayload,
        StoryEnginePayloadV3,
        StoryEngineGenerationSettings,
    ]:
        # request-scope cache (in-process only)
        payload_v3_cache = {}

        raw_ctx = await self.worldbook_service.get_context(
            project_id=payload.project_id, novel_id=payload.novel_id, chapter_id=payload.chapter_id
        )
        context_obj = WorldbookContextResponse.parse_obj(raw_ctx)
        generation_settings = self._resolve_generation_settings(payload.generation_settings)
        merge_settings = ContextMergeSettings(rag_top_n=payload.rag_top_k or 5)
        chapter_story_context: Dict[str, Any] = {
            "mode": "chapter",
            "chapter_brief": payload.chapter_brief,
            "outline_node_id": payload.outline_node_id,
            "target_lang": payload.target_lang,
            "meta": payload.meta or {},
        }
        if context_obj.novel_memory:
            chapter_story_context["novel_memory"] = context_obj.novel_memory.model_dump()

        auto_rag_result = await self.auto_rag_service.run(chapter_request=payload, world_context=context_obj)
        author_hits = auto_rag_result.response.hits or []
        rag_hits = self.auto_rag_service.to_rag_hits(author_hits)
        rag_debug = self.auto_rag_service.build_rag_debug(scene_request=auto_rag_result.scene_request, hits=author_hits)
        payload_v2 = build_story_engine_payload(
            project_id=payload.project_id or "unknown",
            novel_id=payload.novel_id,
            chapter_id=payload.chapter_id,
            request_meta=payload.meta,
            world_context=context_obj,
            rag_hits=rag_hits,
            generation_settings=generation_settings,
            story_context=chapter_story_context,
            merge_settings=merge_settings,
        )

        # request-scope cache key (stable existing inputs only; NO request_id; NO orchestrator_context)
        def _stable_obj(o: Any) -> Any:
            if o is None:
                return None
            if hasattr(o, "model_dump"):
                return o.model_dump(exclude_none=True)
            if is_dataclass(o):
                return asdict(o)
            if isinstance(o, dict):
                return o
            if isinstance(o, (list, tuple)):
                return list(o)
            return str(o)

        key_payload = {
            "project_id": payload.project_id,
            "novel_id": payload.novel_id,
            "chapter_id": payload.chapter_id,
            "scene_type": auto_rag_result.scene_request.scene_type,
            "generation_settings": generation_settings.model_dump(exclude_none=True),
            "template_selection": _stable_obj(auto_rag_result.response.template),
            "merged_context": _stable_obj(payload_v2.merged_context),
            "merged_context_text": payload_v2.merged_context_text,
            "ce_signals": list(auto_rag_result.ce_signals or []),
        }
        key_bytes = json.dumps(key_payload, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
        cache_key = hashlib.sha256(key_bytes).hexdigest()

        # OFF definition: bypass cache branch by treating cache as empty
        def _build_payload_v3_once() -> StoryEnginePayloadV3:
            return self.auto_rag_service.build_payload_v3(
                meta=payload_v2.meta,
                merged_context=payload_v2.merged_context,
                merged_context_text=payload_v2.merged_context_text,
                generation_settings=generation_settings,
                auto_rag=auto_rag_result,
                world_context=context_obj,
            )

        # ON definition: shared dict cache for this service instance (per request lifecycle)
        if cache_key in payload_v3_cache:
            logger.info("payload_v3_cache_hit")
            payload_v3 = payload_v3_cache[cache_key]
        else:
            logger.info("payload_v3_cache_miss")
            payload_v3 = _build_payload_v3_once()
            payload_v3_cache[cache_key] = payload_v3

        rag_snippets = [snippet.model_dump() for snippet in payload_v2.rag_snippets]
        vector_rag_snippets: List[Dict[str, Any]] = list(rag_snippets)

        return (
            context_obj,
            vector_rag_snippets,
            rag_snippets,
            rag_hits,
            rag_debug,
            payload_v2,
            payload_v3,
            generation_settings,
        )

    async def generate_chapter(
        self,
        payload: ChapterRequest,
        debug: bool = False,
        previous_payload_v3: Optional[StoryEnginePayloadV3] = None,
    ) -> ChapterResponse:
        (
            context_obj,
            vector_rag_snippets,
            rag_snippets,
            rag_hits,
            rag_debug,
            payload_v2,
            payload_v3,
            generation_settings,
        ) = await self._build_chapter_payloads(payload)

        payload_v3 = self._apply_revision_driven_payload(payload=payload, payload_v3=payload_v3)

        llm_payload = self._build_chapter_llm_payload(
            request=payload,
            payload_v2=payload_v2,
            payload_v3=payload_v3,
            vector_rag_snippets=vector_rag_snippets,
            rag_snippets=rag_snippets,
            generation_settings=generation_settings,
            rag_debug=rag_debug,
        )
        meta_extra: Dict[str, Any] = {"llm_fallback": False, "llm_error": None}
        now = datetime.utcnow()
        generated_text = ""
        payload_debug: Optional[Dict[str, Any]] = None
        try:
            messages = self._build_chapter_prompt(payload, payload_v3, rag_snippets)
            payload_debug = self._build_payload_debug(
                system_prompt=messages[0]["content"] if messages else None,
                user_prompt=messages[1]["content"] if len(messages) > 1 else None,
                meta_prompt=None,
                llm_payload=llm_payload,
                rag_snippets=rag_snippets,
                debug_off=not self._is_payload_debug_enabled(payload),
                generation_settings=generation_settings,
            )
            llm_response, usage = await self.llm_service.get_llm_response(
                system_prompt=messages[0]["content"],
                conversation_history=messages[1:],
                temperature=generation_settings.temperature,
                top_p=generation_settings.top_p,
                max_tokens=generation_settings.max_tokens,
                user_id=None,
                timeout=240.0,
                response_format=None,
                project_id=payload.project_id,
                chapter_id=None,
                meter_metadata={"flow": "story_chapter"},
                flow="story_chapter",
                llm_override={"model": generation_settings.model or self.llm_model, "max_tokens": generation_settings.max_tokens},
                return_usage=True,
            )
            generated_text = llm_response
            meta_extra["llm_model_used"] = generation_settings.model or self.llm_model
            meta_extra["usage"] = usage
        except Exception as exc:
            generated_text = f"这是一个示例章节文本，章节简介：{payload.chapter_brief or '无'}，目标语言：{payload.target_lang or '默认'}。"
            meta_extra["llm_fallback"] = True
            meta_extra["llm_error"] = str(exc)

        debug_snapshot: Optional[Dict[str, Any]] = None
        if debug:
            orchestrator_trace = (
                payload_v3.orchestrator_context.auto_rag_trace
                if payload_v3 and payload_v3.orchestrator_context
                else None
            )
            debug_snapshot = build_debug_snapshot(
                payload_v3=payload_v3,
                orchestrator_trace=orchestrator_trace,
                eval_context=payload_v3.evaluator_context if payload_v3 else None,
                worldbook_context=payload_v3.worldbook_context if payload_v3 else None,
                previous_payload_v3=previous_payload_v3,
            )

        response = ChapterResponse(
            chapter_id=payload.chapter_id or "mock-chapter-id",
            text=generated_text,
            created_at=now,
            meta={
                "model": meta_extra.get("llm_model_used", generation_settings.model or self.llm_model),
                "temperature": generation_settings.temperature,
                "top_p": generation_settings.top_p,
                "max_tokens": generation_settings.max_tokens,
                "debug": True,
                "input": payload.model_dump(),
                "world_context_used": True,
                "world_characters_count": len(context_obj.characters),
                "llm_payload_preview": llm_payload,
                "llm_fallback": meta_extra.get("llm_fallback", False),
                "llm_error": meta_extra.get("llm_error"),
                **meta_extra,
            },
            rag_hits=rag_hits,
            rag_debug=rag_debug,
            payload_debug=payload_debug,
            payload_v2=payload_v2,
            payload_v3=payload_v3,
            generation_settings=generation_settings,
        )
        if debug and debug_snapshot is not None:
            response.__dict__["debug_snapshot"] = debug_snapshot
        return response

    async def build_chapter_payload(self, payload: ChapterRequest) -> Dict[str, Any]:
        (
            context_obj,
            vector_rag_snippets,
            rag_snippets,
            rag_hits,
            rag_debug,
            payload_v2,
            payload_v3,
            generation_settings,
        ) = await self._build_chapter_payloads(payload)
        payload_v3 = self._apply_revision_driven_payload(payload=payload, payload_v3=payload_v3)
        return self._build_chapter_llm_payload(
            request=payload,
            payload_v2=payload_v2,
            payload_v3=payload_v3,
            vector_rag_snippets=vector_rag_snippets,
            rag_snippets=rag_snippets,
            generation_settings=generation_settings,
            rag_debug=rag_debug,
        )

    async def polish_text(self, payload: PolishRequest) -> PolishResponse:
        now = datetime.utcnow()
        return PolishResponse(
            text=f"【已润色】{payload.text}",
            created_at=now,
            meta={"model": "mock-story-engine", "debug": True, "input": payload.model_dump()},
        )

    async def worldbuild(self, payload: WorldbuildRequest) -> WorldbuildResponse:
        now = datetime.utcnow()
        world_schema = {
            "regions": ["浮云山", "天剑谷"],
            "factions": ["天剑宗", "丹阳阁"],
            "rules": ["灵气复苏", "剑修/丹修体系"],
        }
        return WorldbuildResponse(
            world_schema=world_schema,
            created_at=now,
            meta={"model": "mock-story-engine", "debug": True, "input": payload.model_dump()},
        )

    async def brainstorm(self, payload: BrainstormRequest) -> BrainstormResponse:
        now = datetime.utcnow()
        ideas = [
            BrainstormIdea(title="灵根异变", hook="主角灵根被改写，获得特殊能力"),
            BrainstormIdea(title="宗门内斗", hook="师兄弟暗中角力，主角被卷入"),
            BrainstormIdea(title="秘境试炼", hook="进入秘境获取机缘，遭遇宿敌"),
        ][: payload.count]
        return BrainstormResponse(
            ideas=ideas,
            created_at=now,
            meta={"model": "mock-story-engine", "debug": True, "input": payload.model_dump()},
        )

    async def evaluate(self, payload: EvalRequest) -> EvalResponse:
        now = datetime.utcnow()
        scores = {metric: 0.8 for metric in payload.metrics}
        suggestions = ["节奏可再收紧", "增加角色情绪起伏", "伏笔回收提示"]
        return EvalResponse(
            scores=scores,
            suggestions=suggestions,
            created_at=now,
            meta={"model": "mock-story-engine", "debug": True, "input": payload.model_dump()},
        )

    def _build_outline_prompt(
        self, payload: OutlineRequest, ctx: WorldbookContextResponse, rag_snippets: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        system = "你是一名资深网文编辑，请根据设定生成三幕式大纲。返回 JSON 列表，每项包含 id,title,summary。"
        user_parts = [
            f"题材/想法: {payload.idea}",
            f"目标语言: {payload.target_lang or '默认'}",
        ]
        if payload.style_prefs:
            user_parts.append(f"风格偏好: {payload.style_prefs.model_dump_json()}")
        user_parts.append(
            "世界观(TOON):\n" + toon_encode_worldbook_entities([e.model_dump() for e in ctx.world_entities], "world_entities")
        )
        user_parts.append(
            "角色(TOON):\n" + toon_encode_worldbook_entities([e.model_dump() for e in ctx.characters], "characters")
        )
        if rag_snippets:
            user_parts.append("参考资料片段:\n" + "\n".join(snippet.get("content", "") for snippet in rag_snippets))
        user_content = "\n\n".join(user_parts)
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user_content},
        ]

    def _build_chapter_prompt(
        self, payload: ChapterRequest, payload_v3: StoryEnginePayloadV3, rag_snippets: List[Dict[str, Any]]
    ) -> List[Dict[str, str]]:
        system = "你是一名资深网文作者，请根据设定和大纲生成章节正文。"
        user_parts = [
            f"章节简介: {payload.chapter_brief or '无'}",
            f"目标语言: {payload.target_lang or '默认'}",
        ]
        if payload.style_prefs:
            user_parts.append(f"风格偏好: {payload.style_prefs.model_dump_json()}")
        toon_world = self._worldbook_toon_from_payload_v3(payload_v3)
        if toon_world:
            user_parts.append("世界观(TOON):\n" + toon_world)
        if payload_v3.template_context:
            user_parts.append(
                "场景模板:\n"
                + json.dumps(payload_v3.template_context.model_dump(exclude_none=True), ensure_ascii=False, default=str)
            )
        if payload_v3.pattern_feature_context:
            feature_parts = [f"{sig.feature}({sig.source or 'unknown'})" for sig in payload_v3.pattern_feature_context]
            user_parts.append("模式特征: " + ", ".join(feature_parts))
        if payload_v3.orchestrator_context and payload_v3.orchestrator_context.rag_hits:
            top_hits = payload_v3.orchestrator_context.rag_hits[:3]
            user_parts.append(
                "取材片段:\n" + "\n".join(f"- {hit.doc_id}: {hit.content}" for hit in top_hits if hit and hit.content)
            )
        if payload_v3.merged_context_text:
            user_parts.append("合并上下文:\n" + payload_v3.merged_context_text)
        if rag_snippets:
            user_parts.append("参考资料片段:\n" + "\n".join(snippet.get("content", "") for snippet in rag_snippets))
        revision_mode, revision_context = self._read_revision_mode(payload_v3)
        if revision_mode == "revision_driven":
            user_parts.append(
                "REVISION_CONTEXT:\n"
                + json.dumps(revision_context or {}, ensure_ascii=False, sort_keys=True, default=str)
            )
        user_content = "\n\n".join(user_parts)
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user_content},
        ]

    def _build_chapter_llm_payload(
        self,
        *,
        request: ChapterRequest,
        payload_v2: StoryEnginePayload,
        payload_v3: StoryEnginePayloadV3,
        vector_rag_snippets: List[Dict[str, Any]],
        rag_snippets: List[Dict[str, Any]],
        generation_settings: StoryEngineGenerationSettings,
        rag_debug: Optional[RagSearchDebug] = None,
    ) -> Dict[str, Any]:
        payload_v3_dump = dump_payload_v3_with_extras(payload_v3=payload_v3)
        llm_payload: Dict[str, Any] = {
            "task": "chapter",
            "input": {
                "idea": None,
                "chapter_brief": request.chapter_brief,
                "style_prefs": request.style_prefs.model_dump() if request.style_prefs else None,
            },
            "payload_v3": payload_v3_dump,
            "payload_v2": payload_v2.model_dump(),
            "context": {
                "payload_v3": self._payload_v3_context(payload_v3),
                "compat_v2": {
                    "vector_rag_snippets": vector_rag_snippets,
                    "rag_snippets": rag_snippets,
                },
            },
            "generation_settings": generation_settings.model_dump(),
        }
        if rag_debug:
            llm_payload["rag_debug"] = rag_debug.model_dump()
        return llm_payload

    def _payload_v3_context(self, payload_v3: StoryEnginePayloadV3) -> Dict[str, Any]:
        payload_dump = dump_payload_v3_with_extras(payload_v3=payload_v3)
        return {
            "scene_type": payload_dump.get("scene_type"),
            "template_context": payload_dump.get("template_context"),
            "worldbook_context": payload_dump.get("worldbook_context"),
            "toon_scene_structure": payload_dump.get("toon_scene_structure"),
            "pattern_feature_context": payload_dump.get("pattern_feature_context") or [],
            "orchestrator_context": payload_dump.get("orchestrator_context"),
            "evaluator_context": payload_dump.get("evaluator_context") or {},
            "merged_context": payload_dump.get("merged_context"),
            "merged_context_text": payload_dump.get("merged_context_text"),
            "generation_mode": payload_dump.get("generation_mode"),
            "revision_context": payload_dump.get("revision_context"),
        }

    def _apply_revision_driven_payload(
        self,
        *,
        payload: ChapterRequest,
        payload_v3: StoryEnginePayloadV3,
    ) -> StoryEnginePayloadV3:
        request_meta = payload.meta if isinstance(payload.meta, dict) else {}
        generation_mode = request_meta.get("generation_mode")
        revision_context = request_meta.get("revision_context")
        if generation_mode != "revision_driven":
            return payload_v3
        return build_payload_v3_next(payload_v3=payload_v3, revision_context=revision_context)

    def _read_revision_mode(self, payload_v3: StoryEnginePayloadV3) -> tuple[Optional[str], Optional[Dict[str, Any]]]:
        extra = getattr(payload_v3, "model_extra", None)
        if not isinstance(extra, dict):
            return None, None
        generation_mode = extra.get("generation_mode")
        revision_context = extra.get("revision_context")
        if not isinstance(generation_mode, str):
            generation_mode = None
        if not isinstance(revision_context, dict):
            revision_context = None
        return generation_mode, revision_context

    def _worldbook_toon_from_payload_v3(self, payload_v3: StoryEnginePayloadV3) -> str:
        if not payload_v3.worldbook_context or not payload_v3.worldbook_context.entities:
            return ""
        rows: List[Dict[str, Any]] = []
        for entity in payload_v3.worldbook_context.entities:
            rows.append(
                {
                    "id": entity.id,
                    "type": entity.entity_type or "",
                    "name": entity.name or "",
                    "summary": entity.summary or "",
                    "tags": entity.tags or [],
                }
            )
        return toon_encode_worldbook_entities(rows, "worldbook_context")

    def _build_payload_debug(
        self,
        system_prompt: Optional[str],
        user_prompt: Optional[str],
        meta_prompt: Optional[str],
        llm_payload: Dict[str, Any],
        rag_snippets: List[Dict[str, Any]],
        debug_off: bool = False,
        generation_settings: StoryEngineGenerationSettings | None = None,
    ) -> Optional[Dict[str, Any]]:
        if debug_off:
            return None
        settings_used = generation_settings or StoryEngineGenerationSettings(
            model=self.llm_model,
            temperature=self.temperature,
            top_p=self.top_p,
            max_tokens=self.max_tokens,
        )
        messages: List[Dict[str, Any]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        if meta_prompt:
            messages.append({"role": "system", "content": meta_prompt, "name": "meta"})
        if user_prompt:
            messages.append({"role": "user", "content": user_prompt})
        return {
            "system_prompt": system_prompt,
            "meta_prompt": meta_prompt,
            "user_prompt": user_prompt,
            "model_config": {
                "model": settings_used.model or self.llm_model,
                "temperature": settings_used.temperature,
                "top_p": settings_used.top_p,
                "max_tokens": settings_used.max_tokens,
            },
            "rag_snippets": deepcopy(rag_snippets),
            "payload_builder_output": deepcopy(llm_payload),
            "llm_payload": deepcopy(llm_payload),
            "messages": messages,
        }

    async def _build_vector_rag_snippets(
        self, payload: Any
    ) -> tuple[List[Dict[str, Any]], Optional[List[RagSearchHit]], Optional[RagSearchDebug]]:
        """
        使用 StoryRagService 取得 RAG 結果，並轉為 dict 列表。
        僅當 payload.use_rag 為 True 時啟用，否則回傳空列表。
        """
        if not getattr(payload, "use_rag", False):
            return [], None, None
        query_text = getattr(payload, "chapter_brief", None) or getattr(payload, "idea", None) or ""
        query_text = query_text.strip() if isinstance(query_text, str) else ""
        if not query_text:
            return [], None, None
        top_k = getattr(payload, "rag_top_k", 5) or 5
        project_id = getattr(payload, "project_id", None)
        start = time.perf_counter()
        try:
            rag_response = await self.story_rag_service.rag_engine.search(
                RAGSearchRequest(query=query_text, project_id=project_id, top_k=top_k)
            )
        except Exception as exc:
            logger.warning("RAG search failed in StoryEngineService: %s", exc)
            return [], None, None

        elapsed_ms = (time.perf_counter() - start) * 1000
        results: List[Dict[str, Any]] = []
        rag_hits: List[RagSearchHit] = []
        for hit in rag_response.hits:
            metadata: Dict[str, Any]
            if hasattr(hit, "metadata"):
                meta_dump = getattr(hit, "metadata").model_dump() if hasattr(hit.metadata, "model_dump") else {}
                metadata = meta_dump
            else:
                metadata = getattr(hit, "metadata", {}) or {}

            content = getattr(hit, "text", "") or ""
            doc_id = str(getattr(hit, "document_id", None) or getattr(hit, "id", "unknown"))
            chunk_id = getattr(hit, "chunk_id", None)
            rag_hits.append(
                RagSearchHit(
                    doc_id=doc_id,
                    chunk_id=str(chunk_id) if chunk_id is not None else None,
                    content=content,
                    vector_score=getattr(hit, "vector_score", None),
                    keyword_score=getattr(hit, "keyword_score", None),
                    hybrid_score=getattr(hit, "score", None),
                    metadata=metadata or None,
                )
            )

            results.append(
                {
                    "document_id": doc_id,
                    "chunk_id": chunk_id,
                    "content": content,
                    "text": content,
                    "score": getattr(hit, "score", 0.0),
                    "vector_score": getattr(hit, "vector_score", 0.0),
                    "keyword_score": getattr(hit, "keyword_score", 0.0),
                    "metadata": metadata,
                }
            )

        debug_payload = rag_response.debug or {}
        debug_payload = dict(debug_payload)
        debug_payload.setdefault("backend", debug_payload.get("backend", "sqlite"))
        debug_payload.setdefault("query", query_text)
        debug_payload.setdefault("top_k", top_k)
        debug_payload.setdefault("hit_count", len(rag_hits))
        debug_payload["elapsed_ms"] = debug_payload.get("elapsed_ms", round(elapsed_ms, 4))
        debug_payload.setdefault("alpha", 0.85)
        rag_debug = RagSearchDebug(**debug_payload)

        return results, rag_hits or None, rag_debug

    def _is_payload_debug_enabled(self, payload: Any) -> bool:
        debug_off = getattr(payload, "debug_off", False)
        meta_obj = getattr(payload, "meta", None)
        if isinstance(meta_obj, dict) and meta_obj.get("debug_off"):
            debug_off = True
        return not debug_off
