from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from pydantic import ValidationError
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.extraction_plan import ExtractionPlanPreview
from ...schemas.resource_library import ExtractionOptions, NovelImportRead
from ...schemas.user import UserInDB
from ...services.novel_import_service import NovelImportService

router = APIRouter(prefix="/api/import", tags=["Import & Extraction"])


@router.post("/upload", response_model=NovelImportRead, status_code=status.HTTP_201_CREATED)
async def upload_novel_file(
    file: UploadFile = File(...),
    auto_extract: bool = Form(False),
    project_id: Optional[str] = Form(None),
    extraction_options: Optional[str] = Form(None),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> NovelImportRead:
    """接收上傳檔案並可選擇立即執行拆解。"""
    options = None
    if extraction_options:
        try:
            options = ExtractionOptions.model_validate_json(extraction_options)
        except ValidationError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="拆解選項格式錯誤") from exc

    service = NovelImportService(session)
    return await service.upload_file(
        user_id=current_user.id,
        file=file,
        project_id=project_id,
        auto_extract=auto_extract,
        options=options,
    )


@router.post("/extract/{import_id}", response_model=NovelImportRead)
async def trigger_extraction(
    import_id: int,
    options: ExtractionOptions,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> NovelImportRead:
    service = NovelImportService(session)
    return await service.trigger_extraction(import_id=import_id, user_id=current_user.id, options=options)


@router.post("/plan/{import_id}", response_model=ExtractionPlanPreview)
async def preview_extraction_plan(
    import_id: int,
    options: ExtractionOptions,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> ExtractionPlanPreview:
    service = NovelImportService(session)
    return await service.preview_plan(import_id=import_id, user_id=current_user.id, options=options)


@router.get("/extractions/{import_id}", response_model=NovelImportRead)
async def get_extraction_result(
    import_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> NovelImportRead:
    service = NovelImportService(session)
    return await service.get_import(import_id, current_user.id)


@router.get("/history", response_model=List[NovelImportRead])
async def get_import_history(
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> List[NovelImportRead]:
    service = NovelImportService(session)
    return await service.list_imports(current_user.id)


@router.post("/cancel/{import_id}", response_model=NovelImportRead)
async def cancel_import_job(
    import_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> NovelImportRead:
    service = NovelImportService(session)
    return await service.cancel_import(import_id=import_id, user_id=current_user.id)


@router.delete("/partial/{import_id}", response_model=NovelImportRead)
async def clear_partial_import(
    import_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> NovelImportRead:
    service = NovelImportService(session)
    return await service.reset_partial_results(import_id=import_id, user_id=current_user.id)
