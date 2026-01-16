from __future__ import annotations

import re
from typing import List, Optional

from fastapi import HTTPException, status

from ..core.config import settings
from ..schemas.chat_assistant import ChatAssistantCommand, ChatAssistantResponse
from ..schemas.resource_plan import ResourcePlanGenerateRequest
from app.validators.p4_author_visible_gate_v1 import (
    GateViolation,
    P4OutputEnvelope,
    apply_p4_author_visible_gates_v1,
)
from .batch_job_service import BatchJobService
from .novel_service import NovelService
from .resource_binder_service import ResourceBinderService
from .token_meter_service import TokenMeterService


class ChatAssistantService:
    """
    將使用者的自然語言指令對應到既有服務，例如 Token 成本、評估摘要、資源計畫與批次任務狀態。
    功能會依照系統旗標自動降級：若 TokenMeter / ResourceBinder 未啟用，則回傳提示訊息。
    """

    def __init__(self, session):
        self.session = session
        self.novel_service = NovelService(session)
        self.token_meter_service = TokenMeterService(session)
        self.resource_binder_service = ResourceBinderService(session)
        self.batch_job_service = BatchJobService(session)

    async def execute(self, user_id: int, payload: ChatAssistantCommand) -> ChatAssistantResponse:
        message = (payload.message or "").strip()
        if not message:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="訊息不可為空")

        lowered = message.lower()
        if self._matches(lowered, ["token", "成本", "預算", "cost"]):
            return await self._handle_token_summary(user_id, payload)
        if self._matches(lowered, ["evaluation", "評估", "審稿", "report"]):
            return await self._handle_evaluation_summary(user_id, payload)
        if self._matches(lowered, ["resource", "資源", "plan", "計畫"]):
            return await self._handle_resource_plan(user_id, payload)
        if self._matches(lowered, ["batch", "任務", "佇列", "queue"]):
            return await self._handle_batch_status(user_id, payload)

        return self._finalize_response(
            ChatAssistantResponse(
                intent="fallback",
                summary="目前支援：查 Token 成本/預算、查看章節評估摘要、產生資源計畫、查詢批次任務狀態。",
                payload={},
            )
        )

    # ------------------------------------------------------------------
    # Intent handlers
    # ------------------------------------------------------------------
    async def _handle_token_summary(self, user_id: int, payload: ChatAssistantCommand) -> ChatAssistantResponse:
        await self._ensure_project(payload.project_id, user_id)
        try:
            summary = await self.token_meter_service.summarize_usage(payload.project_id)
        except HTTPException as exc:  # TokenMeter 未啟用時回傳友善訊息
            if exc.status_code == status.HTTP_503_SERVICE_UNAVAILABLE:
                return self._finalize_response(
                    ChatAssistantResponse(
                        intent="token_summary",
                        summary=exc.detail or "TokenMeter 功能未啟用，暫無法取得成本資訊。",
                        payload={},
                    )
                )
            raise
        currency = settings.token_meter_currency
        project_cost = summary.get("total_cost", 0.0)
        monthly_cost = summary.get("monthly_cost", 0.0)
        return self._finalize_response(
            ChatAssistantResponse(
                intent="token_summary",
                summary=f"專案累計 {project_cost:.4f} {currency}，本月 {monthly_cost:.4f} {currency}。",
                payload=summary,
            )
        )

    async def _handle_evaluation_summary(self, user_id: int, payload: ChatAssistantCommand) -> ChatAssistantResponse:
        await self._ensure_project(payload.project_id, user_id)
        records = await self.novel_service.list_recent_evaluations(
            project_id=payload.project_id,
            user_id=user_id,
            chapter_id=payload.chapter_id,
            limit=5,
        )
        if not records:
            summary = "找不到評估紀錄，可先在寫作工作台觸發 Evaluation。"
        else:
            latest = records[0]
            chapter_no = latest.get("chapter_number") or "-"
            decision = latest.get("decision") or "pending"
            summary = f"最近的評估（第 {chapter_no} 章）決議 {decision}，共 {len(records)} 筆。"
        await self._record_token_usage(
            project_id=payload.project_id,
            stage="chat_assistant.evaluation_summary",
            metadata={"chapter_id": payload.chapter_id, "records": len(records)},
        )
        return self._finalize_response(
            ChatAssistantResponse(
                intent="evaluation_summary",
                summary=summary,
                payload={"evaluations": records},
            )
        )
        await self._record_token_usage(
            project_id=payload.project_id,
            stage="chat_assistant.evaluation_summary",
            metadata={"chapter_id": payload.chapter_id, "records": len(records)},
        )

    async def _handle_resource_plan(self, user_id: int, payload: ChatAssistantCommand) -> ChatAssistantResponse:
        await self._ensure_project(payload.project_id, user_id)
        request = ResourcePlanGenerateRequest(
            project_id=payload.project_id,
            chapter_id=payload.chapter_id,
            chapter_title=None,
            outline_hint=None,
            focus_characters=None,
            include_material_ids=None,
            force_refresh=False,
        )
        try:
            plan = await self.resource_binder_service.generate_plan(user_id, request)
        except HTTPException as exc:
            if exc.status_code == status.HTTP_503_SERVICE_UNAVAILABLE:
                return self._finalize_response(
                    ChatAssistantResponse(
                        intent="resource_plan",
                        summary=exc.detail or "ResourceBinder 未啟用，暫無法生成資源計畫。",
                        payload={},
                    )
                )
            raise
        summary = (
            f"已生成資源計畫：角色 {len(plan.cast)}，場景 {len(plan.locations)}，"
            f"規則 {len(plan.rules)}，道具 {len(plan.props)}。"
        )
        await self._record_token_usage(
            project_id=payload.project_id,
            stage="chat_assistant.resource_plan",
            metadata={"chapters": payload.chapter_id},
            context_stats=(plan.token_stats.model_dump() if plan.token_stats else None),
        )
        return self._finalize_response(
            ChatAssistantResponse(
                intent="resource_plan",
                summary=summary,
                payload={
                    "cast": plan.cast,
                    "locations": plan.locations,
                    "props": plan.props,
                    "rules": plan.rules,
                    "quotes": plan.quotes,
                    "missing_categories": plan.missing_categories,
                },
            )
        )

    async def _handle_batch_status(self, user_id: int, payload: ChatAssistantCommand) -> ChatAssistantResponse:
        jobs = await self.batch_job_service.list_jobs(user_id)
        if not jobs:
            return self._finalize_response(
                ChatAssistantResponse(
                    intent="batch_status",
                    summary="目前沒有批次任務，試著在管理後台建立一個批次上傳吧。",
                    payload={"jobs": []},
                )
            )

        job_id = self._extract_first_number(payload.message)
        target_job = None
        if job_id:
            target_job = next((job for job in jobs if job.id == job_id), None)
        if not target_job:
            target_job = jobs[0]

        recent_items = await self.batch_job_service.list_items(target_job.id, limit=5)
        summary = (
            f"共有 {len(jobs)} 個批次任務。"
            f"任務 #{target_job.id} 狀態 {target_job.status}，"
            f"{target_job.processed_items}/{target_job.total_items} 已處理。"
        )
        await self._record_token_usage(
            project_id=payload.project_id,
            stage="chat_assistant.batch_status",
            metadata={"job_id": target_job.id, "status": target_job.status},
        )
        payload_jobs = [
            {
                "id": job.id,
                "job_type": job.job_type,
                "status": job.status,
                "total_items": job.total_items,
                "processed_items": job.processed_items,
                "success_count": job.success_count,
                "fail_count": job.fail_count,
                "created_at": job.created_at.isoformat() if job.created_at else None,
            }
            for job in jobs
        ]
        payload_items = [
            {
                "filename": item.filename,
                "status": item.status,
                "error": item.error_message,
                "sequence_no": item.sequence_no,
            }
            for item in recent_items
        ]
        return self._finalize_response(
            ChatAssistantResponse(
                intent="batch_status",
                summary=summary,
                payload={"jobs": payload_jobs, "items": payload_items},
            )
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------
    async def _ensure_project(self, project_id: Optional[str], user_id: int) -> None:
        if not project_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="請提供 project_id")
        await self.novel_service.ensure_project_owner(project_id, user_id)

    def _finalize_response(self, response: ChatAssistantResponse) -> ChatAssistantResponse:
        self._gate_author_visible_text(response.summary or "")
        return response

    def _gate_author_visible_text(self, text: str) -> None:
        try:
            apply_p4_author_visible_gates_v1(
                P4OutputEnvelope(
                    channel="chat",
                    text=text,
                    is_observation_only=True,
                    advice_mode=False,
                    author_confirmed=False,
                )
            )
        except GateViolation as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="author_visible_gate_fail",
            ) from exc

    def _matches(self, text: str, keywords: List[str]) -> bool:
        return any(keyword in text for keyword in keywords)

    def _extract_first_number(self, text: Optional[str]) -> Optional[int]:
        if not text:
            return None
        match = re.search(r"(?:#|no\.?)\s*(\d+)", text, flags=re.IGNORECASE)
        if match:
            return int(match.group(1))
        digit = re.search(r"\d+", text)
        if digit:
            return int(digit.group(0))
        return None

    async def _record_token_usage(
        self,
        *,
        project_id: Optional[str],
        stage: str,
        metadata: Optional[dict] = None,
        context_stats: Optional[dict] = None,
    ) -> None:
        if not project_id or not settings.enable_token_meter:
            return
        payload_meta = {"stage": stage}
        if metadata:
            payload_meta.update(metadata)
        if context_stats:
            payload_meta["context_packet"] = {"format": "toon", **context_stats}
        try:
            await self.token_meter_service.record_usage(
                project_id=project_id,
                chapter_id=None,
                provider="system",
                model="chat-assistant",
                prompt_tokens=0,
                completion_tokens=0,
                context_tokens=0,
                cost_override=0.0,
                metadata=payload_meta,
            )
        except HTTPException:
            return
