from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.habits import WritingHabit
from ..models.rewrite import RewriteHistory


class HabitTrackerService:
    """簡易寫作習慣統計，聚合改寫行為。"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def record_from_rewrite(self, history: RewriteHistory) -> None:
        today = datetime.utcnow().date()
        habit = await self._get_or_create(history.user_id, today)
        stats = habit.stats_json or {}
        stats["rewrite_count"] = stats.get("rewrite_count", 0) + 1
        if history.style_hint:
            style_key = f"style_{history.style_hint}"
            stats[style_key] = stats.get(style_key, 0) + 1
        habit.stats_json = stats
        await self.session.commit()

    async def _get_or_create(self, user_id: int, metric_date: date) -> WritingHabit:
        result = await self.session.execute(
            select(WritingHabit).where(WritingHabit.user_id == user_id, WritingHabit.metric_date == metric_date)
        )
        habit = result.scalar_one_or_none()
        if habit:
            return habit
        habit = WritingHabit(user_id=user_id, metric_date=metric_date, stats_json={"rewrite_count": 0})
        self.session.add(habit)
        await self.session.commit()
        await self.session.refresh(habit)
        return habit
