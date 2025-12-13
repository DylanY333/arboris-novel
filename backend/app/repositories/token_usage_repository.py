from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import func, select, JSON
from sqlalchemy import cast as sa_cast
from sqlalchemy import String
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import TokenUsage


class TokenUsageRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_record(
        self,
        *,
        project_id: str,
        chapter_id: Optional[int],
        provider: str,
        model: str,
        prompt_tokens: int,
        completion_tokens: int,
        total_tokens: int,
        cost: float,
        currency: str,
        metadata: Optional[dict],
        occurred_at: Optional[datetime] = None,
    ) -> TokenUsage:
        record = TokenUsage(
            project_id=project_id,
            chapter_id=chapter_id,
            provider=provider,
            model=model,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
            total_tokens=total_tokens,
            cost=cost,
            currency=currency,
            metadata=metadata,
            occurred_at=occurred_at,
        )
        self.session.add(record)
        await self.session.flush()
        return record

    async def list_records(
        self,
        *,
        project_id: Optional[str] = None,
        chapter_id: Optional[int] = None,
        provider: Optional[str] = None,
        model: Optional[str] = None,
        stage: Optional[str] = None,
        flow: Optional[str] = None,
        since: Optional[datetime] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[TokenUsage]:
        stmt = select(TokenUsage).order_by(TokenUsage.occurred_at.desc(), TokenUsage.id.desc())
        if project_id:
            stmt = stmt.where(TokenUsage.project_id == project_id)
        if chapter_id is not None:
            stmt = stmt.where(TokenUsage.chapter_id == chapter_id)
        if provider:
            stmt = stmt.where(TokenUsage.provider == provider)
        if model:
            stmt = stmt.where(TokenUsage.model == model)
        if stage:
            stmt = stmt.where(func.json_extract(TokenUsage.metadata_, "$.stage") == stage)
        if flow:
            stmt = stmt.where(func.json_extract(TokenUsage.metadata_, "$.flow") == flow)
        if since:
            stmt = stmt.where(TokenUsage.occurred_at >= since)
        if limit:
            stmt = stmt.limit(limit)
        if offset:
            stmt = stmt.offset(offset)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def summarize(
        self,
        *,
        project_id: Optional[str] = None,
        since: Optional[datetime] = None,
    ) -> dict[str, float]:
        stmt = select(
            func.coalesce(func.sum(TokenUsage.prompt_tokens), 0).label("prompt_tokens"),
            func.coalesce(func.sum(TokenUsage.completion_tokens), 0).label("completion_tokens"),
            func.coalesce(func.sum(TokenUsage.total_tokens), 0).label("total_tokens"),
            func.coalesce(func.sum(TokenUsage.cost), 0).label("cost"),
            func.coalesce(func.count(TokenUsage.id), 0).label("records"),
        )
        if project_id:
            stmt = stmt.where(TokenUsage.project_id == project_id)
        if since:
            stmt = stmt.where(TokenUsage.occurred_at >= since)
        result = await self.session.execute(stmt)
        row = result.first()
        if not row:
            return {"prompt_tokens": 0.0, "completion_tokens": 0.0, "total_tokens": 0.0, "cost": 0.0, "records": 0}
        return {
            "prompt_tokens": float(row.prompt_tokens or 0),
            "completion_tokens": float(row.completion_tokens or 0),
            "total_tokens": float(row.total_tokens or 0),
            "cost": float(row.cost or 0),
            "records": int(row.records or 0),
        }

    async def aggregate_by_stage(self, project_id: Optional[str]) -> dict[str, dict]:
        stmt = select(TokenUsage.metadata_).where(TokenUsage.metadata_.is_not(None))
        if project_id:
            stmt = stmt.where(TokenUsage.project_id == project_id)
        result = await self.session.execute(stmt)
        buckets: dict[str, dict[str, float]] = {}
        for metadata in result.scalars().all():
            if not isinstance(metadata, dict):
                continue
            stage = metadata.get("stage") or "unknown"
            bucket = buckets.setdefault(stage, {"cost": 0.0, "tokens": 0, "records": 0})
            bucket["cost"] += float(metadata.get("cost", 0) or 0)
            bucket["tokens"] += int(metadata.get("total_tokens", 0) or 0)
            bucket["records"] += 1
        return buckets

    async def aggregate_context_savings(
        self,
        *,
        project_id: Optional[str] = None,
    ) -> dict[str, float]:
        stmt = select(TokenUsage.metadata_).where(TokenUsage.metadata_.is_not(None))
        if project_id:
            stmt = stmt.where(TokenUsage.project_id == project_id)
        result = await self.session.execute(stmt)
        total_json = 0
        total_toon = 0
        samples = 0
        for metadata in result.scalars().all():
            if not isinstance(metadata, dict):
                continue
            packet = metadata.get("context_packet")
            if not isinstance(packet, dict):
                continue
            json_chars = packet.get("json_chars")
            toon_chars = packet.get("toon_chars")
            if not isinstance(json_chars, (int, float)) or not isinstance(toon_chars, (int, float)):
                continue
            samples += 1
            total_json += int(json_chars)
            total_toon += int(toon_chars)
        return {
            "samples": samples,
            "json_chars": total_json,
            "toon_chars": total_toon,
        }
