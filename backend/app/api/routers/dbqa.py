from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from ...core.dependencies import get_current_user
from ...schemas.dbqa import DBQAHealthEntryRead, DBQAHealthMatrixRead
from ...schemas.user import UserInDB
from ...services.dbqa_runtime_service import DBQARuntimeService

router = APIRouter(prefix="/api/dbqa", tags=["DBQA"])


def get_service() -> DBQARuntimeService:
    return DBQARuntimeService()


@router.get("/health-matrix", response_model=DBQAHealthMatrixRead)
async def get_dbqa_health_matrix(
    service: DBQARuntimeService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> DBQAHealthMatrixRead:
    return await service.get_health_matrix()

@router.get("/health-matrix/{provider}", response_model=DBQAHealthEntryRead)
async def get_dbqa_provider_health(
    provider: str,
    service: DBQARuntimeService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> DBQAHealthEntryRead:
    try:
        return await service.get_provider_health(provider)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail=f"Unknown DBQA provider: {provider}") from exc
