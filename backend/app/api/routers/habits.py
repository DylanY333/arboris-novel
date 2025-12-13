from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.habits import MonthlyReport
from ...schemas.user import UserInDB
from ...services.monthly_report_service import MonthlyReportService

router = APIRouter(prefix="/api/habits", tags=["Habits"])


def get_service(session: AsyncSession = Depends(get_session)) -> MonthlyReportService:
    return MonthlyReportService(session)


@router.get("/report", response_model=MonthlyReport)
async def get_monthly_report(
    month: str | None = Query(default=None, description="YYYY-MM"),
    service: MonthlyReportService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> MonthlyReport:
    return await service.generate_report(current_user.id, month)
