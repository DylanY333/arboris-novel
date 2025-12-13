from __future__ import annotations

import json
from typing import Optional

from fastapi import HTTPException, status

from ..core.config import settings
from ..repositories.council_log_repository import CouncilLogRepository
from ..schemas.council import (
    CouncilAskRequest,
    CouncilAskResponse,
    CouncilLogListResponse,
    CouncilLogRead,
    CouncilRunRequest,
)
from ..schemas.token_meter import TokenEstimateResponse
from ..services.novel_service import NovelService
from ..services.token_meter_service import TokenMeterService
from ..utils.context_packet import compute_token_savings, render_toon_packet


class ModelCouncilService:
    """提供三模型委員會相關操作：成本預估、審議執行與紀錄查詢。"""

    def __init__(self, session):
        self.session = session
        self.novel_service = NovelService(session)
        self.token_meter_service = TokenMeterService(session)
        self.repo = CouncilLogRepository(session)

    async def preview_session(self, user_id: int, payload: CouncilAskRequest) -> CouncilAskResponse:
        await self.novel_service.ensure_project_owner(payload.project_id, user_id)
        if not settings.enable_model_council:
            return CouncilAskResponse(enabled=False, estimate=None, warnings=["Model Council 功能未啟用"])
        warnings: list[str] = []
        estimate: Optional[TokenEstimateResponse] = None
        try:
            estimate = await self.token_meter_service.estimate_cost(payload.to_token_request())
        except HTTPException as exc:
            warnings.append(f"Token 預估失敗：{exc.detail}")
        return CouncilAskResponse(enabled=True, estimate=estimate, warnings=warnings)

    async def run_session(self, user_id: int, payload: CouncilRunRequest) -> CouncilLogRead:
        self._ensure_enabled()
        await self.novel_service.ensure_project_owner(payload.project_id, user_id)
        estimate = await self._safe_estimate(payload)
        token_prompt = estimate.prompt_tokens if estimate else payload.prompt_chars or 0
        token_completion = estimate.completion_tokens if estimate else int((payload.completion_words or 0) * 1.3)
        cost = estimate.cost if estimate else 0.0

        briefing_stats = None
        briefing_format = (settings.council_briefing_format or "json").lower()
        if payload.briefing:
            try:
                json_packet = json.dumps(payload.briefing, ensure_ascii=False, indent=2)
            except (TypeError, ValueError):
                json_packet = json.dumps({"briefing": payload.briefing}, ensure_ascii=False, indent=2)
            try:
                toon_packet = render_toon_packet(payload.briefing)
            except Exception:
                toon_packet = ""
            briefing_stats = compute_token_savings(json_packet, toon_packet)
            if briefing_format == "toon" and toon_packet.strip():
                briefing_stats["format"] = "toon"
            else:
                briefing_stats["format"] = "json"
        record = await self.repo.create(
            project_id=payload.project_id,
            chapter_id=payload.chapter_id,
            topic=payload.topic,
            session_mode=payload.session_mode,
            briefing_json=payload.briefing,
            amendments_json=payload.amendments,
            critiques_json=payload.critiques,
            votes_json=payload.votes,
            shadow_test_json=payload.shadow_test,
            decision=payload.decision,
            patch_json=payload.patch,
            token_prompt=token_prompt,
            token_completion=token_completion,
            cost=cost,
        )
        await self.session.commit()

        await self._record_token_usage(
            project_id=payload.project_id,
            chapter_id=payload.chapter_id,
            provider=payload.provider,
            model=payload.model,
            token_prompt=token_prompt,
            token_completion=token_completion,
            context_tokens=estimate.context_tokens if estimate else 0,
            cost=cost,
            briefing_meta=briefing_stats,
            stage="council",
        )
        return CouncilLogRead.model_validate(record)

    async def list_logs(
        self,
        user_id: int,
        *,
        project_id: str,
        chapter_id: Optional[int],
        limit: int,
        offset: int,
    ) -> CouncilLogListResponse:
        await self.novel_service.ensure_project_owner(project_id, user_id)
        logs = await self.repo.list_logs(project_id=project_id, chapter_id=chapter_id, limit=limit, offset=offset)
        return CouncilLogListResponse(
            items=[CouncilLogRead.model_validate(log) for log in logs],
            total=len(logs),
        )

    def _ensure_enabled(self) -> None:
        if not settings.enable_model_council:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="Model Council 功能未啟用")

    async def _safe_estimate(self, payload: CouncilRunRequest) -> Optional[TokenEstimateResponse]:
        try:
            request = CouncilAskRequest(
                project_id=payload.project_id,
                chapter_id=payload.chapter_id,
                topic=payload.topic,
                prompt_chars=payload.prompt_chars or 0,
                context_chars=payload.context_chars or [],
                expected_output_words=payload.completion_words or 0,
                persona_overhead_tokens=payload.persona_overhead_tokens or 0,
                provider=payload.provider,
                model=payload.model,
            )
            result = await self.token_meter_service.estimate_cost(request.to_token_request())
            return result
        except HTTPException:
            return None

    async def _record_token_usage(
        self,
        *,
        project_id: str,
        chapter_id: Optional[int],
        provider: Optional[str],
        model: Optional[str],
        token_prompt: int,
        token_completion: int,
        context_tokens: int,
        cost: float,
        briefing_meta: Optional[dict],
        stage: str = "orchestrator.council",
    ) -> None:
        if not settings.enable_token_meter:
            return
        total_tokens = (token_prompt or 0) + (context_tokens or 0) + (token_completion or 0)
        metadata = {
            "stage": stage,
            "flow": "council",
            "total_tokens": total_tokens,
            "cost": cost,
        }
        if briefing_meta:
            metadata["context_packet"] = briefing_meta
        try:
            await self.token_meter_service.record_usage(
                project_id=project_id,
                chapter_id=chapter_id,
                provider=provider,
                model=model or settings.openai_model_name,
                prompt_tokens=token_prompt,
                completion_tokens=token_completion,
                context_tokens=context_tokens or 0,
                cost_override=cost,
                metadata=metadata,
            )
        except HTTPException:
            return
