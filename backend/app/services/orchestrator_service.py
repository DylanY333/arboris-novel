from __future__ import annotations

import logging
import json
from dataclasses import dataclass, field
from typing import Any, Dict, Optional

from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from ..core.config import settings
from ..schemas.resource_plan import ResourcePlanGenerateRequest
from .chapter_context_service import ChapterContextService
from .evaluation_service import EvaluationPayload, EvaluationResult, EvaluationService
from .llm_service import LLMService
from .model_council_service import ModelCouncilService
from .novel_service import NovelService
from .prompt_service import PromptService
from .resource_binder_service import ResourceBinderService
from .vector_store_service import VectorStoreService
from ..schemas.council import CouncilRunRequest
from ..schemas.dramatic import PlotEdgeCreate, PlotNodeCreate, StorylineMapCreate, RelationEdgeCreate
from ..services.dramatic_graph_service import DramaticGraphService
from ..services.relationship_extraction_service import RelationshipExtractionService
from ..services.plot_structure_service import PlotStructureService
from ..services.token_meter_service import TokenMeterService
from ..utils.json_utils import remove_think_tags, unwrap_markdown_json

logger = logging.getLogger(__name__)


@dataclass
class OrchestratorJob:
    """封裝一次章節生成/協作任務的輸入參數。"""

    project_id: str
    chapter_id: Optional[int]
    user_id: int
    prompt: str
    mode: str = "write"
    extra: Dict[str, Any] = field(default_factory=dict)


@dataclass
class OrchestratorResult:
    """協調器返回的統一結果格式。"""

    success: bool
    content: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    error: Optional[str] = None


class OrchestratorService:
    """
    頂層協調器占位實作。

    後續將串接：
    - ResourceBinder：取得資源計劃
    - ContextService：組裝上下文包
    - Writer：撰寫章節
    - Evaluation：質檢與 ModelCouncil
    - TokenMeter：成本記錄
    """

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.novel_service = NovelService(session)
        self.resource_binder = ResourceBinderService(session)
        self.model_council = ModelCouncilService(session)
        self.llm_service = LLMService(session)
        self.prompt_service = PromptService(session)
        self.token_meter = TokenMeterService(session)
        self.dramatic_graph_service = DramaticGraphService(session)
        self.relationship_service = RelationshipExtractionService(session)
        self.plot_service = PlotStructureService(session)
        self.evaluation = EvaluationService(session=session, llm_service=self.llm_service, prompt_service=self.prompt_service)
        try:
            vector_store = VectorStoreService()
        except Exception as exc:  # pragma: no cover - 初始化向量庫缺少依賴時仍允許啟動
            logger.warning("初始化向量庫失敗，將以空結果回退: %s", exc)
            vector_store = None
        self.context_service = ChapterContextService(
            llm_service=self.llm_service,
            vector_store=vector_store,
        )

    async def run_chapter(self, job: OrchestratorJob) -> OrchestratorResult:
        """
        串接 ResourceBinder / Context / Writer / Evaluation / TokenMeter / Council 的精簡流程。

        為避免在尚未配置完整模型時阻塞流程，Writer 與 Evaluation 目前以輕量組合文本回傳，
        但保留 Token 記錄與錯誤處理，方便後續擴充。
        """
        base_meta: Dict[str, Any] = {"project_id": job.project_id, "chapter_id": job.chapter_id, "mode": job.mode}
        stage_meta: Dict[str, Any] = {
            "resource_plan": None,
            "context": None,
            "evaluation": None,
            "council_log": None,
            "usage": {},
            "status": {},
            "errors": {},
            "trace": [],
        }
        try:
            await self.novel_service.ensure_project_owner(job.project_id, job.user_id)
        except HTTPException as exc:
            return OrchestratorResult(success=False, error=self._exc_detail(exc), metadata={**base_meta, "status_code": exc.status_code})

        try:
            plan = await self._safe_generate_plan(job)
            stage_meta["resource_plan"] = plan
            if plan and plan.get("error") and settings.enable_resource_binder:
                raise HTTPException(status_code=500, detail=f"Resource plan failed: {plan.get('error')}")
            stage_meta["status"]["plan"] = "ok"
            stage_meta["trace"].append({"stage": "plan", "status": "ok"})
            await self._record_stage_usage(job, stage="plan", text=json.dumps(plan, ensure_ascii=False))

            context_packet = await self._safe_build_context(job)
            stage_meta["context"] = {"chunks": len(context_packet.get("chunks") or []), "error": context_packet.get("error")}
            stage_meta["status"]["context"] = "ok" if not context_packet.get("error") else "warn"
            stage_meta["trace"].append({"stage": "context", "status": stage_meta["status"]["context"], "chunks": stage_meta["context"]["chunks"]})
            if context_packet:
                merged_text = "\n".join([c.get("content") or "" for c in (context_packet.get("chunks") or [])])
                await self._record_stage_usage(job, stage="context", text=merged_text)

            try:
                draft, writer_usage = await self._run_writer(job, plan, context_packet)
                if writer_usage:
                    writer_usage = dict(writer_usage)
                    writer_usage.setdefault("stage", "orchestrator.write")
                    writer_usage.setdefault("flow", job.mode or "writing")
                    stage_meta["usage"]["writer"] = writer_usage
                stage_meta["status"]["writer"] = "ok"
                stage_meta["trace"].append({"stage": "writer", "status": "ok", "chars": len(draft or "")})
            except HTTPException as exc:
                stage_meta["errors"]["writer"] = self._exc_detail(exc)
                stage_meta["trace"].append({"stage": "writer", "status": "failed", "error": self._exc_detail(exc)})
                raise
            except Exception as exc:
                stage_meta["errors"]["writer"] = str(exc)
                stage_meta["trace"].append({"stage": "writer", "status": "failed", "error": str(exc)})
                raise
            eval_result, eval_error = await self._safe_evaluate(job, draft)
            if isinstance(eval_result, tuple):
                eval_result = eval_result[0]
            stage_meta["evaluation"] = eval_result.__dict__ if eval_result else None
            eval_usage = None
            if eval_result and getattr(eval_result, "usage_meta", None):
                eval_usage = dict(eval_result.usage_meta)
            elif self.llm_service.last_usage:
                eval_usage = dict(self.llm_service.last_usage)
            if eval_usage is not None:
                eval_usage.setdefault("stage", "orchestrator.evaluation")
                eval_usage.setdefault("flow", "evaluation")
                stage_meta["usage"]["evaluation"] = eval_usage
            if eval_error:
                stage_meta["errors"]["evaluation"] = eval_error
            stage_meta["status"]["evaluation"] = "ok" if eval_result else ("skipped" if job.extra.get("disable_evaluation") else "warn")
            stage_meta["trace"].append(
                {
                    "stage": "evaluation",
                    "status": stage_meta["status"]["evaluation"],
                    "scores": getattr(eval_result, "__dict__", None) if eval_result else None,
                    "error": eval_error,
                }
            )
            council_log = await self._maybe_run_council(job, draft, eval_result)
            stage_meta["council_log"] = council_log
            council_usage = None
            if council_log and self.llm_service.last_usage:
                council_usage = dict(self.llm_service.last_usage)
            if council_usage is not None:
                council_usage.setdefault("stage", "orchestrator.council")
                council_usage.setdefault("flow", "council")
                stage_meta["usage"]["council"] = council_usage
            if council_log and council_log.get("error"):
                stage_meta["errors"]["council"] = council_log.get("error")
            stage_meta["status"]["council"] = "ok" if council_log else ("skipped" if job.extra.get("disable_council") else "warn")
            stage_meta["trace"].append(
                {
                    "stage": "council",
                    "status": stage_meta["status"]["council"],
                    "error": council_log.get("error") if isinstance(council_log, dict) else None,
                }
            )
            graph_summary = await self._update_graphs(job, draft)
            if graph_summary:
                stage_meta["graph"] = graph_summary
                stage_meta["trace"].append({"stage": "graph", "status": "ok", **graph_summary})
            await self.session.commit()
        except HTTPException as exc:
            await self.session.rollback()
            metadata = {**base_meta, **stage_meta, "status_code": exc.status_code}
            return OrchestratorResult(success=False, error=self._exc_detail(exc), metadata=metadata)
        except Exception as exc:  # pragma: no cover - 保底
            await self.session.rollback()
            logger.exception("Orchestrator 執行失敗")
            metadata = {**base_meta, **stage_meta}
            return OrchestratorResult(success=False, error=str(exc), metadata=metadata)

        metadata = {**base_meta, **stage_meta, "council_enabled": settings.enable_model_council}
        logger.info("Orchestrator 完成 project=%s chapter=%s trace=%s", job.project_id, job.chapter_id, stage_meta["trace"])
        return OrchestratorResult(success=True, content=draft, metadata=metadata, error=None)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    async def _update_graphs(self, job: OrchestratorJob, draft: Optional[str]) -> Optional[dict]:
        """
        在章節完成後，嘗試更新 Dramatic Graph / Plot Graph。
        抽取邏輯仍為占位：目前僅將結果存為空；未來可接 LLM/規則抽取。
        """
        if not draft:
            return None
        try:
            relation_creates = await self.relationship_service.extract_from_chapter(
                project_id=job.project_id,
                chapter_id=job.chapter_id,
                chapter_text=draft,
                hints=job.extra.get("relation_hints") if job.extra else None,
            )
            if relation_creates:
                await self.relationship_service.save_relations(relation_creates)
            plot_nodes, plot_edges, storylines = await self.plot_service.extract_structure(
                project_id=job.project_id,
                chapter_id=job.chapter_id,
                chapter_text=draft,
                hints=job.extra.get("plot_hints") if job.extra else None,
            )
            if plot_nodes or plot_edges or storylines:
                await self.plot_service.save_nodes_edges(
                    plot_nodes,
                    plot_edges,
                    storylines,
                )
            return {
                "relations_written": len(relation_creates),
                "plot_nodes_written": len(plot_nodes),
                "plot_edges_written": len(plot_edges),
                "storylines_written": len(storylines),
            }
        except Exception as exc:  # pragma: no cover - 防守性寫入
            logger.warning("更新 Dramatic/Plot Graph 失敗，但不阻塞寫作流程: %s", exc)
            return {"error": str(exc)}
        return None

    async def _safe_generate_plan(self, job: OrchestratorJob) -> Optional[dict]:
        try:
            payload = ResourcePlanGenerateRequest(
                project_id=job.project_id,
                chapter_id=job.chapter_id,
                chapter_title=job.extra.get("chapter_title"),
                outline_hint=job.extra.get("outline_hint"),
                focus_characters=job.extra.get("focus_characters"),
                include_material_ids=job.extra.get("include_material_ids"),
                force_refresh=job.extra.get("force_refresh", False),
            )
            plan = await self.resource_binder.generate_plan(user_id=job.user_id, payload=payload)
            return plan.model_dump()
        except HTTPException as exc:
            logger.warning("ResourceBinder 失敗: %s", exc.detail)
            return {"error": self._exc_detail(exc)}
        except Exception as exc:  # pragma: no cover - 防禦未知錯誤
            logger.exception("ResourceBinder 發生未預期錯誤")
            return {"error": str(exc)}

    async def _safe_build_context(self, job: OrchestratorJob) -> dict:
        query_text = job.extra.get("outline_hint") or job.prompt or job.extra.get("chapter_title") or ""
        try:
            return await self.context_service.build_context_packet(
                project_id=job.project_id,
                query_text=query_text,
                user_id=job.user_id,
            )
        except Exception as exc:  # pragma: no cover - 檢索可回退
            logger.warning("Context 構建失敗，返回空結果: %s", exc)
            return {"query": query_text, "chunks": [], "summaries": [], "error": str(exc)}

    def _build_draft(self, job: OrchestratorJob, plan: Optional[dict], context_packet: dict) -> str:
        """目前以簡易拼接作為 Writer 佔位，方便前端展示。"""
        parts = [f"# {job.extra.get('chapter_title') or '草稿'}", job.prompt or ""]
        if plan and not plan.get("error"):
            sections = []
            for key in ("cast", "locations", "props", "rules", "quotes"):
                items = plan.get(key) or []
                if items:
                    title = key.capitalize()
                    bullet = "\n".join(f"- {item.get('title')}: {item.get('summary') or ''}" for item in items[:5])
                    sections.append(f"## {title}\n{bullet}")
            if sections:
                parts.append("\n".join(sections))
        chunks = context_packet.get("chunks") or []
        if chunks:
            chunk_lines = []
            for idx, chunk in enumerate(chunks, start=1):
                title = chunk.get("chapter_title") or f"第{chunk.get('chapter_number')}章"
                chunk_lines.append(f"### 參考 {idx}（{title}）\n{chunk.get('content')}")
            parts.append("\n\n".join(chunk_lines))
        return "\n\n".join([p for p in parts if p.strip()])

    async def _run_writer(self, job: OrchestratorJob, plan: Optional[dict], context_packet: dict) -> tuple[str, Optional[dict]]:
        """調用 LLM 完成實際寫作。"""
        writer_prompt = await self.prompt_service.get_prompt("writing")
        if not writer_prompt:
            logger.error("缺少 'writing' 提示詞，無法生成內容")
            raise HTTPException(status_code=500, detail="缺少 'writing' 提示詞")
        payload = {
            "instruction": job.prompt,
            "chapter_title": job.extra.get("chapter_title"),
            "mode": job.mode,
            "resource_plan": plan,
            "context_packet": context_packet,
            "extras": job.extra,
        }
        response, usage_meta = await self.llm_service.get_llm_response(
            system_prompt=writer_prompt,
            conversation_history=[{"role": "user", "content": json.dumps(payload, ensure_ascii=False)}],
            temperature=job.extra.get("temperature", 0.85),
            user_id=job.user_id,
            timeout=480.0,
            project_id=job.project_id,
            chapter_id=job.chapter_id,
            meter_metadata={"stage": "orchestrator.write", "mode": job.mode},
            flow="writing",
            return_usage=True,
        )
        cleaned = remove_think_tags(response)
        normalized = unwrap_markdown_json(cleaned)
        try:
            parsed = json.loads(normalized)
            if isinstance(parsed, dict) and parsed.get("content"):
                return parsed.get("content"), usage_meta
            return normalized, usage_meta
        except json.JSONDecodeError:
            return cleaned, usage_meta

    async def _safe_evaluate(self, job: OrchestratorJob, draft: str) -> tuple[Optional[EvaluationResult], Optional[str]]:
        if job.extra.get("disable_evaluation"):
            return None, None
        try:
            payload = EvaluationPayload(
                project_id=job.project_id,
                chapter_id=job.chapter_id,
                chapter_text=draft,
                metadata={
                    "mode": job.mode,
                    "user_id": job.user_id,
                    "stage": "orchestrator.evaluation",
                    "flow": "evaluation",
                },
            )
            result = await self.evaluation.evaluate_chapter(payload)
            return result, None
        except Exception as exc:  # pragma: no cover - 質檢失敗不應阻塞產出
            logger.warning("Evaluation 失敗，略過: %s", exc)
            return None, str(exc)

    async def _maybe_run_council(
        self,
        job: OrchestratorJob,
        draft: str,
        eval_result: Optional[EvaluationResult],
    ) -> Optional[dict]:
        """在配置啟用且請求要求時，記錄一筆 Council 決策。"""
        if not settings.enable_model_council or job.extra.get("disable_council") or not job.extra.get("enable_council"):
            return None
        briefing = {
            "chapter_title": job.extra.get("chapter_title"),
            "summary": job.extra.get("outline_hint"),
            "resource_plan": job.extra.get("resource_plan_preview") or {},
            "evaluation": eval_result.__dict__ if eval_result else {},
        }
        payload = CouncilRunRequest(
            project_id=job.project_id,
            chapter_id=job.chapter_id,
            topic=job.extra.get("council_topic") or job.extra.get("chapter_title") or "章節審議",
            decision=job.extra.get("council_decision"),
            briefing=briefing,
            prompt_chars=len(draft),
            completion_words=len(draft.split()),
            provider=None,
            model=settings.openai_model_name,
        )
        try:
            record = await self.model_council.run_session(user_id=job.user_id, payload=payload)
            return record.model_dump()
        except HTTPException as exc:
            logger.warning("ModelCouncil 執行失敗: %s", exc.detail)
            return {"error": self._exc_detail(exc)}
        except Exception as exc:  # pragma: no cover
            logger.exception("ModelCouncil 發生未預期錯誤")
            return {"error": str(exc)}

    @staticmethod
    def _exc_detail(exc: HTTPException) -> str:
        return exc.detail if isinstance(exc.detail, str) else str(exc.detail)

    async def _record_stage_usage(self, job: OrchestratorJob, *, stage: str, text: str):
        """對非 LLM 環節的簡易 Token 計量。"""
        if not settings.enable_token_meter or not job.project_id:
            return
        prompt_tokens = self.token_meter._chars_to_tokens(len(text or ""))
        if prompt_tokens <= 0:
            return
        try:
            # 這裡不提交 completion_tokens，純輸入計量
            # 使用 record_usage 會重新計算 cost，提供基礎觀測
            # 元資料標示 stage 方便後續篩選
            self.token_meter.session = self.session  # 確保使用同一交易
            await self.token_meter.record_usage(
                project_id=job.project_id,
                chapter_id=job.chapter_id,
                provider=None,
                model=settings.openai_model_name,
                prompt_tokens=prompt_tokens,
                completion_tokens=0,
                context_tokens=0,
                metadata={"stage": f"orchestrator.{stage}", "flow": job.mode or "writing", "mode": job.mode},
            )
        except Exception:  # pragma: no cover - 計量失敗不阻塞主流程
            logger.warning("TokenMeter 記錄 %s 失敗，略過", stage, exc_info=True)


__all__ = ["OrchestratorJob", "OrchestratorResult", "OrchestratorService"]
