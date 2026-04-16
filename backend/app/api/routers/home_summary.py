from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.surface_summary import HomeSummaryResponse
from ...schemas.user import UserInDB
from ...services.surface_summary_service import SurfaceSummaryService

router = APIRouter(prefix="/api/home", tags=["Home"])


def get_surface_summary_service(session: AsyncSession = Depends(get_session)) -> SurfaceSummaryService:
    return SurfaceSummaryService(session)


@router.get("/summary", response_model=HomeSummaryResponse)
async def read_home_summary(
    service: SurfaceSummaryService = Depends(get_surface_summary_service),
    current_user: UserInDB = Depends(get_current_user),
) -> HomeSummaryResponse:
    return await service.get_home_summary(current_user.id)
