from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.rewrite import RewriteApplyRequest, RewriteRequest, RewriteSuggestionResponse
from ...schemas.user import UserInDB
from ...services.rewrite_assistant_service import RewriteAssistantService

router = APIRouter(prefix="/api/rewrite", tags=["Rewrite"])


def get_service(session: AsyncSession = Depends(get_session)) -> RewriteAssistantService:
    return RewriteAssistantService(session)


@router.post("/suggestions", response_model=RewriteSuggestionResponse)
async def get_rewrite_suggestions(
    payload: RewriteRequest,
    service: RewriteAssistantService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> RewriteSuggestionResponse:
    return await service.get_suggestions(current_user.id, payload)


@router.post("/apply")
async def apply_rewrite(
    payload: RewriteApplyRequest,
    service: RewriteAssistantService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> dict:
    await service.apply(current_user.id, payload)
    return {"status": "ok"}
