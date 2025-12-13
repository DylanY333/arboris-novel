from __future__ import annotations

from typing import List

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.material import (
    MaterialCategoryCreate,
    MaterialCategoryRead,
    MaterialCategoryUpdate,
    MaterialCreate,
    MaterialPublishRequest,
    MaterialQuery,
    MaterialRead,
    MaterialUpdate,
)
from ...schemas.user import UserInDB
from ...services.material_service import MaterialService

router = APIRouter(prefix="/api/materials", tags=["Materials"])


@router.get("/categories", response_model=List[MaterialCategoryRead])
async def list_material_categories(
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    service = MaterialService(session)
    return await service.list_categories()


@router.post("/categories", response_model=MaterialCategoryRead, status_code=status.HTTP_201_CREATED)
async def create_material_category(
    payload: MaterialCategoryCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    if not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="僅限管理員操作")
    service = MaterialService(session)
    return await service.create_category(payload)


@router.patch("/categories/{category_id}", response_model=MaterialCategoryRead)
async def update_material_category(
    category_id: int,
    payload: MaterialCategoryUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    if not current_user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="僅限管理員操作")
    service = MaterialService(session)
    return await service.update_category(category_id, payload)


@router.get("", response_model=List[MaterialRead])
async def list_materials(
    query: MaterialQuery = Depends(),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    service = MaterialService(session)
    return await service.list_materials(query)


@router.post("", response_model=MaterialRead, status_code=status.HTTP_201_CREATED)
async def create_material(
    payload: MaterialCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    service = MaterialService(session)
    return await service.create_material(payload, current_user)


@router.get("/{material_id}", response_model=MaterialRead)
async def get_material_detail(
    material_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    service = MaterialService(session)
    return await service.get_material(material_id, current_user)


@router.patch("/{material_id}", response_model=MaterialRead)
async def update_material(
    material_id: int,
    payload: MaterialUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    service = MaterialService(session)
    return await service.update_material(material_id, payload, current_user)


@router.delete("/{material_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_material(
    material_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    service = MaterialService(session)
    await service.delete_material(material_id, current_user)
    return None


@router.post("/{material_id}/publish", response_model=MaterialRead)
async def publish_material(
    material_id: int,
    payload: MaterialPublishRequest,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    service = MaterialService(session)
    return await service.publish_material(material_id, is_public=payload.is_public, user=current_user)


@router.post("/upload", response_model=MaterialRead, status_code=status.HTTP_201_CREATED)
async def upload_material(
    file: UploadFile = File(...),
    title: str | None = Form(None),
    summary: str | None = Form(None),
    category_id: int | None = Form(None),
    tags: str | None = Form(None),
    is_public: bool = Form(False),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    """
    以檔案建立素材，並自動建立附件紀錄。
    tags 以逗號分隔。
    """
    service = MaterialService(session)
    tag_list = [tag.strip() for tag in (tags or "").split(",") if tag.strip()]
    payload = MaterialCreate(
        title=title or file.filename,
        summary=summary,
        category_id=category_id,
        tags=tag_list or None,
        status="draft",
        is_public=is_public,
    )
    return await service.upload_material_with_attachment(payload, file, current_user)
