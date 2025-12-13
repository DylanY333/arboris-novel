from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.habits import MonthlyReport as MonthlyReportModel, WritingHabit
from ..schemas.habits import MonthlyReport


class MonthlyReportService:
    """根據寫作習慣生成月報，暫以簡易統計填充。"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def generate_report(self, user_id: int, month: str | None = None) -> MonthlyReport:
        target_month = month or datetime.utcnow().strftime("%Y-%m")
        start_date, end_date = self._month_range(target_month)

        habits = await self._load_habits(user_id, start_date, end_date)
        summary = self._build_summary(habits)

        existing = await self._load_existing(user_id, target_month)
        if existing:
            existing.summary_json = summary
            await self.session.commit()
            return MonthlyReport.model_validate(existing)

        record = MonthlyReportModel(user_id=user_id, month=target_month, summary_json=summary)
        self.session.add(record)
        await self.session.commit()
        await self.session.refresh(record)
        return MonthlyReport.model_validate(record)

    async def _load_habits(self, user_id: int, start: date, end: date) -> list[WritingHabit]:
        result = await self.session.execute(
            select(WritingHabit).where(
                and_(WritingHabit.user_id == user_id, WritingHabit.metric_date >= start, WritingHabit.metric_date < end)
            )
        )
        return list(result.scalars().all())

    async def _load_existing(self, user_id: int, month: str) -> MonthlyReportModel | None:
        result = await self.session.execute(
            select(MonthlyReportModel).where(
                and_(MonthlyReportModel.user_id == user_id, MonthlyReportModel.month == month)
            )
        )
        return result.scalar_one_or_none()

    def _build_summary(self, habits: list[WritingHabit]) -> dict:
        rewrite_total = 0
        style_stats: dict[str, int] = {}
        for habit in habits:
            stats = habit.stats_json or {}
            rewrite_total += stats.get("rewrite_count", 0)
            for key, value in stats.items():
                if key.startswith("style_"):
                    style_stats[key] = style_stats.get(key, 0) + int(value)
        return {
            "rewrite_total": rewrite_total,
            "style_breakdown": style_stats,
            "days_tracked": len(habits),
        }

    def _month_range(self, month: str) -> tuple[date, date]:
        year, month_num = month.split("-")
        start = date(int(year), int(month_num), 1)
        if start.month == 12:
            end = date(start.year + 1, 1, 1)
        else:
            end = date(start.year, start.month + 1, 1)
        return start, end
