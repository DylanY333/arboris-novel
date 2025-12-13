from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...models.inspiration import HighlightNode as HighlightNodeModel
from ...schemas.inspiration import HighlightNode
from ...schemas.user import UserInDB
from ...services.highlight_extraction_service import HighlightExtractionService

router = APIRouter(prefix="/api/highlights", tags=["Highlights"])


class ChapterHighlightRequest(BaseModel):
    chapter_id: int


def get_service(session: AsyncSession = Depends(get_session)) -> HighlightExtractionService:
    return HighlightExtractionService(session)


@router.post("/extract", response_model=list[HighlightNode])
async def extract_highlights(
    payload: ChapterHighlightRequest,
    service: HighlightExtractionService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> list[HighlightNode]:
    return await service.extract_from_chapter(payload.chapter_id)


@router.get("/by_chapter", response_model=list[HighlightNode])
async def get_highlights_by_chapter(
    chapter_id: int = Query(..., description="章節 ID"),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> list[HighlightNode]:
    result = await session.execute(
        select(HighlightNodeModel).where(HighlightNodeModel.chapter_id == chapter_id).order_by(HighlightNodeModel.id)
    )
    return [HighlightNode.model_validate(item) for item in result.scalars().all()]
