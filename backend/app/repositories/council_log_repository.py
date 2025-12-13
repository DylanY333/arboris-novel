from __future__ import annotations

from typing import List, Optional

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import CouncilLog


class CouncilLogRepository:
    """三模型委員會審議記錄的存取。"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(
        self,
        *,
        project_id: str,
        chapter_id: Optional[int],
        topic: str,
        session_mode: str,
        briefing_json: Optional[dict],
        amendments_json: Optional[dict],
        critiques_json: Optional[dict],
        votes_json: Optional[dict],
        shadow_test_json: Optional[dict],
        decision: Optional[str],
        patch_json: Optional[dict],
        token_prompt: int,
        token_completion: int,
        cost: float,
    ) -> CouncilLog:
        record = CouncilLog(
            project_id=project_id,
            chapter_id=chapter_id,
            topic=topic,
            session_mode=session_mode,
            briefing_json=briefing_json,
            amendments_json=amendments_json,
            critiques_json=critiques_json,
            votes_json=votes_json,
            shadow_test_json=shadow_test_json,
            decision=decision,
            patch_json=patch_json,
            token_prompt=token_prompt,
            token_completion=token_completion,
            cost=cost,
        )
        self.session.add(record)
        await self.session.flush()
        await self.session.refresh(record)
        return record

    async def list_logs(
        self,
        *,
        project_id: str,
        chapter_id: Optional[int],
        limit: int,
        offset: int,
    ) -> List[CouncilLog]:
        stmt: Select[CouncilLog] = (
            select(CouncilLog)
            .where(CouncilLog.project_id == project_id)
            .order_by(CouncilLog.created_at.desc())
            .offset(offset)
        )
        if chapter_id is not None:
            stmt = stmt.where(CouncilLog.chapter_id == chapter_id)
        if limit:
            stmt = stmt.limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def get(self, log_id: int) -> Optional[CouncilLog]:
        stmt: Select[CouncilLog] = select(CouncilLog).where(CouncilLog.id == log_id)
        result = await self.session.execute(stmt)
        return result.scalars().first()
