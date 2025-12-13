from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.prompt_module import PromptModuleCreate, PromptModuleRead, PromptModuleUpdate
from ...schemas.user import UserInDB
from ...services.prompt_engine_service import PromptEngineService

router = APIRouter(prefix="/api/prompt-modules", tags=["PromptEngine"])


def get_service(session: AsyncSession = Depends(get_session)) -> PromptEngineService:
    return PromptEngineService(session)


@router.get("/", response_model=list[PromptModuleRead])
async def list_prompt_modules(
    category: str | None = Query(None, description="可選過濾 category"),
    service: PromptEngineService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> list[PromptModuleRead]:
    modules = await service.list(category=category)
    return [PromptModuleRead.model_validate(item) for item in modules]


@router.get("/{module_id}", response_model=PromptModuleRead)
async def get_prompt_module(
    module_id: str,
    service: PromptEngineService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> PromptModuleRead:
    module = await service.get(module_id)
    if not module:
        raise HTTPException(status_code=404, detail="Prompt module not found")
    return PromptModuleRead.model_validate(module)


@router.post("/", response_model=PromptModuleRead)
async def create_prompt_module(
    payload: PromptModuleCreate,
    service: PromptEngineService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> PromptModuleRead:
    created = await service.create(payload)
    return PromptModuleRead.model_validate(created)


@router.patch("/{module_id}", response_model=PromptModuleRead)
async def update_prompt_module(
    module_id: str,
    payload: PromptModuleUpdate,
    service: PromptEngineService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> PromptModuleRead:
    updated = await service.update(module_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Prompt module not found")
    return PromptModuleRead.model_validate(updated)
