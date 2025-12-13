from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import List, Optional, Sequence

from fastapi import HTTPException, status

from ..core.config import settings
from ..repositories.token_usage_repository import TokenUsageRepository
from ..schemas.token_meter import TokenBudgetSnapshot, TokenEstimateRequest, TokenEstimateResponse


@dataclass
class TokenComputation:
    provider: str
    model: str
    prompt_tokens: int
    context_tokens: int
    completion_tokens: int
    total_tokens: int
    cost: float
    currency: str
    context_limit: int
    warnings: List[str]
    downgrade_hint: Optional[str]


class TokenMeterService:
    def __init__(self, session):
        self.session = session
        self.repo = TokenUsageRepository(session)

    async def estimate_cost(self, payload: TokenEstimateRequest) -> TokenEstimateResponse:
        computation = self._compute_tokens(
            provider=payload.provider,
            model=payload.model,
            prompt_chars=payload.prompt_chars,
            context_chars=payload.context_chars,
            persona_overhead_tokens=payload.persona_overhead_tokens,
            expected_output_words=payload.expected_output_words,
            actual_prompt_tokens=payload.actual_prompt_tokens,
            actual_completion_tokens=payload.actual_completion_tokens,
        )
        budget_snapshot = None
        warnings = list(computation.warnings)
        if payload.project_id and settings.enable_token_meter:
            budget_snapshot = await self._build_budget_snapshot(payload.project_id)
            warnings.extend(self._budget_warnings(budget_snapshot))
        return TokenEstimateResponse(
            enabled=settings.enable_token_meter,
            provider=computation.provider,
            model=computation.model,
            prompt_tokens=computation.prompt_tokens,
            context_tokens=computation.context_tokens,
            completion_tokens=computation.completion_tokens,
            total_tokens=computation.total_tokens,
            cost=round(computation.cost, 6),
            currency=computation.currency,
            warnings=self._deduplicate(warnings),
            downgrade_hint=computation.downgrade_hint,
            context_limit=computation.context_limit,
            budget=budget_snapshot,
        )

    async def record_usage(
        self,
        *,
        project_id: str,
        chapter_id: Optional[int],
        provider: Optional[str],
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
        context_tokens: int = 0,
        cost_override: Optional[float] = None,
        metadata: Optional[dict] = None,
    ):
        if not settings.enable_token_meter:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="TokenMeter 功能未啟用")
        computation = self._compute_tokens(
            provider=provider,
            model=model,
            prompt_chars=0,
            context_chars=[],
            persona_overhead_tokens=0,
            expected_output_words=0,
            actual_prompt_tokens=prompt_tokens,
            actual_completion_tokens=completion_tokens,
            actual_context_tokens=context_tokens,
        )
        input_tokens = computation.prompt_tokens + computation.context_tokens
        metadata = metadata or {}
        metadata.setdefault("prompt_tokens_only", prompt_tokens)
        metadata.setdefault("context_tokens", context_tokens)
        metadata.setdefault("total_tokens", computation.total_tokens)
        metadata.setdefault("cost", cost_override if cost_override is not None else computation.cost)
        record = await self.repo.create_record(
            project_id=project_id,
            chapter_id=chapter_id,
            provider=computation.provider,
            model=computation.model,
            prompt_tokens=input_tokens,
            completion_tokens=computation.completion_tokens,
            total_tokens=computation.total_tokens,
            cost=cost_override if cost_override is not None else computation.cost,
            currency=computation.currency,
            metadata=metadata,
        )
        await self.session.commit()
        return record

    async def list_usage(
        self,
        *,
        project_id: Optional[str],
        chapter_id: Optional[int],
        provider: Optional[str],
        model: Optional[str],
        limit: int,
        offset: int,
        stage: Optional[str] = None,
        flow: Optional[str] = None,
        since: Optional[datetime] = None,
    ):
        if not settings.enable_token_meter:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="TokenMeter 功能未啟用")
        return await self.repo.list_records(
            project_id=project_id,
            chapter_id=chapter_id,
            provider=provider,
            model=model,
            stage=stage,
            flow=flow,
            since=since,
            limit=limit,
            offset=offset,
        )

    async def summarize_usage(self, project_id: Optional[str]) -> dict:
        if not settings.enable_token_meter:
            raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="TokenMeter 功能未啟用")
        totals = await self.repo.summarize(project_id=project_id)
        month_start = self._month_start()
        monthly = await self.repo.summarize(project_id=project_id, since=month_start)
        budget = await self._build_budget_snapshot(project_id) if project_id else None
        savings = await self.repo.aggregate_context_savings(project_id=project_id)
        # 分階段統計（如果 metadata.stage 有提供）
        stage_breakdown = await self.repo.aggregate_by_stage(project_id=project_id)
        context_summary = None
        if savings["samples"]:
            delta_chars = savings["json_chars"] - savings["toon_chars"]
            percent = round((delta_chars / savings["json_chars"]) * 100, 2) if savings["json_chars"] else 0.0
            context_summary = {
                "samples": savings["samples"],
                "json_chars": savings["json_chars"],
                "toon_chars": savings["toon_chars"],
                "delta_chars": delta_chars,
                "delta_percent": percent,
            }
        return {
            "total_cost": totals["cost"],
            "total_tokens": totals["total_tokens"],
            "records": totals["records"],
            "monthly_cost": monthly["cost"],
            "monthly_tokens": monthly["total_tokens"],
            "budget": budget,
            "context_savings": context_summary,
            "stage_breakdown": stage_breakdown,
        }

    async def _build_budget_snapshot(self, project_id: str) -> TokenBudgetSnapshot:
        month_start = self._month_start()
        project_totals = await self.repo.summarize(project_id=project_id)
        workspace_monthly = await self.repo.summarize(project_id=None, since=month_start)
        project_budget = settings.token_meter_project_budget
        monthly_budget = settings.token_meter_monthly_budget
        return TokenBudgetSnapshot(
            project_spent=project_totals["cost"],
            project_budget=project_budget,
            project_ratio=(project_totals["cost"] / project_budget) if project_budget and project_totals["cost"] else None,
            monthly_spent=workspace_monthly["cost"],
            monthly_budget=monthly_budget,
            monthly_ratio=(workspace_monthly["cost"] / monthly_budget) if monthly_budget and workspace_monthly["cost"] else None,
        )

    def _compute_tokens(
        self,
        *,
        provider: Optional[str],
        model: str,
        prompt_chars: int,
        context_chars: Optional[Sequence[int]],
        persona_overhead_tokens: int,
        expected_output_words: int,
        actual_prompt_tokens: Optional[int],
        actual_completion_tokens: Optional[int],
        actual_context_tokens: Optional[int] = None,
    ) -> TokenComputation:
        resolved_provider = (provider or self._guess_provider(model)).lower()
        rates = settings.token_meter_rates
        key = f"{resolved_provider}/{model}"
        fallback_key = next(iter(rates.keys()))
        pricing = rates.get(key) or rates.get(key.lower()) or rates.get(fallback_key) or {"prompt": 0.0, "completion": 0.0, "context": 128000}
        prompt_tokens = actual_prompt_tokens if actual_prompt_tokens is not None else self._chars_to_tokens(prompt_chars)
        if actual_context_tokens is not None:
            context_tokens = actual_context_tokens
        else:
            context_tokens = sum(self._chars_to_tokens(val) for val in (context_chars or [])) + max(persona_overhead_tokens, 0)
        completion_tokens = actual_completion_tokens if actual_completion_tokens is not None else self._words_to_tokens(expected_output_words)
        total_tokens = prompt_tokens + context_tokens + completion_tokens
        prompt_rate = float(pricing.get("prompt", 0))
        completion_rate = float(pricing.get("completion", prompt_rate))
        context_limit = int(pricing.get("context", 128000) or 128000)
        cost = ((prompt_tokens + context_tokens) / 1000.0) * prompt_rate + (completion_tokens / 1000.0) * completion_rate
        warnings: List[str] = []
        downgrade_hint: Optional[str] = None
        utilization = total_tokens / context_limit if context_limit else 0
        if utilization >= 0.9:
            warnings.append("上下文佔用超過 90%，建議裁剪 RAG 或拆分章節。")
        if utilization >= 1:
            warnings.append("上下文超過模型限制，必須精簡輸入內容。")
            downgrade_hint = "reduce_context"
        return TokenComputation(
            provider=resolved_provider,
            model=model,
            prompt_tokens=prompt_tokens,
            context_tokens=context_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            cost=cost,
            currency=settings.token_meter_currency,
            context_limit=context_limit,
            warnings=warnings,
            downgrade_hint=downgrade_hint,
        )

    @staticmethod
    def _chars_to_tokens(char_count: int) -> int:
        return max(0, math.ceil(char_count * 0.6))

    @staticmethod
    def _words_to_tokens(word_count: int) -> int:
        return max(0, math.ceil(word_count * 1.3))

    @staticmethod
    def _guess_provider(model: Optional[str]) -> str:
        name = (model or "").lower()
        if "claude" in name:
            return "anthropic"
        if "deepseek" in name:
            return "deepseek"
        if "qwen" in name:
            return "aliyun"
        if "glm" in name:
            return "zhipu"
        return "openai"

    @staticmethod
    def _deduplicate(values: List[str]) -> List[str]:
        seen = set()
        ordered: List[str] = []
        for value in values:
            if not value or value in seen:
                continue
            seen.add(value)
            ordered.append(value)
        return ordered

    @staticmethod
    def _budget_warnings(snapshot: Optional[TokenBudgetSnapshot]) -> List[str]:
        if not snapshot:
            return []
        warnings: List[str] = []
        warn = settings.token_meter_warn_threshold
        critical = settings.token_meter_critical_threshold
        if snapshot.project_budget and snapshot.project_ratio:
            if snapshot.project_ratio >= critical:
                warnings.append("專案成本已超過預算，將自動觸發降級策略。")
            elif snapshot.project_ratio >= warn:
                warnings.append("專案成本逼近預算，建議縮短上下文或切換較小模型。")
        if snapshot.monthly_budget and snapshot.monthly_ratio:
            if snapshot.monthly_ratio >= critical:
                warnings.append("本月全局成本已達臨界，建議暫停高成本任務。")
        return warnings

    @staticmethod
    def _month_start() -> datetime:
        now = datetime.now(timezone.utc)
        return now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
