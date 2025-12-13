from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.inspiration import (
    IdeaEvaluation,
    CreativeNodeRead,
    InspirationDraft,
    InspirationEvaluateRequest,
    InspirationGenerateRequest,
    InspirationAdoptRequest,
    InspirationCaptureRequest,
    InspirationCaptureResult,
    HighlightNode,
    ScenarioTemplate,
)
from ...schemas.user import UserInDB
from ...services.inspiration_service import InspirationService
from ...services.inspiration_capture_service import InspirationCaptureService
from ...models.inspiration import HighlightNode as HighlightNodeModel
from ...models.inspiration import ScenarioTemplate as ScenarioTemplateModel, InspirationCaptured

router = APIRouter(prefix="/api/inspiration", tags=["Inspiration"])


def get_service(session: AsyncSession = Depends(get_session)) -> InspirationService:
    return InspirationService(session)

def get_capture_service(session: AsyncSession = Depends(get_session)) -> InspirationCaptureService:
    return InspirationCaptureService(session)


@router.post("/generate", response_model=InspirationDraft)
async def generate_inspiration_draft(
    payload: InspirationGenerateRequest,
    service: InspirationService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> InspirationDraft:
    return await service.generate_draft(current_user.id, payload)


@router.post("/evaluate", response_model=IdeaEvaluation)
async def evaluate_inspiration(
    payload: InspirationEvaluateRequest,
    service: InspirationService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> IdeaEvaluation:
    return await service.evaluate_idea(current_user.id, payload)


@router.post("/adopt", response_model=list[CreativeNodeRead])
async def adopt_inspiration_draft(
    payload: InspirationAdoptRequest,
    service: InspirationService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> list[CreativeNodeRead]:
    return await service.adopt_draft(current_user.id, payload)


@router.post("/capture", response_model=InspirationCaptureResult)
async def capture_inspiration(
    payload: InspirationCaptureRequest,
    service: InspirationCaptureService = Depends(get_capture_service),
    current_user: UserInDB = Depends(get_current_user),
) -> InspirationCaptureResult:
    return await service.capture(current_user.id, payload)


@router.get("/{inspiration_id}", response_model=InspirationCaptureResult)
async def get_inspiration_detail(
    inspiration_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> InspirationCaptureResult:
    record = await session.get(InspirationCaptured, inspiration_id)
    if not record or record.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="靈感不存在")
    highlights_result = await session.execute(
        select(HighlightNodeModel).where(HighlightNodeModel.inspiration_id == inspiration_id)
    )
    templates_result = await session.execute(
        select(ScenarioTemplateModel).where(ScenarioTemplateModel.inspiration_id == inspiration_id)
    )
    highlights = [HighlightNode.model_validate(item) for item in highlights_result.scalars().all()]
    templates = [ScenarioTemplate.model_validate(item) for item in templates_result.scalars().all()]
    return InspirationCaptureResult(inspiration_id=inspiration_id, highlights=highlights, templates=templates)
