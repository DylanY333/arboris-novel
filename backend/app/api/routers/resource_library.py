from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.resource_library import (
    GlobalArtifactCreate,
    GlobalArtifactRead,
    GlobalArtifactUpdate,
    GlobalCharacterCreate,
    GlobalCharacterRead,
    GlobalCharacterUpdate,
    GlobalEventCreate,
    GlobalEventRead,
    GlobalEventUpdate,
    GlobalOrganizationCreate,
    GlobalOrganizationRead,
    GlobalOrganizationUpdate,
    GlobalWorldSettingCreate,
    GlobalWorldSettingRead,
    GlobalWorldSettingUpdate,
    LinkResourceRequest,
    ProjectResourceLinkRead,
)
from ...schemas.user import UserInDB
from ...services.resource_library_service import ResourceLibraryService

router = APIRouter(prefix="/api/resources", tags=["Resource Library"])


def get_service(session: AsyncSession) -> ResourceLibraryService:
    return ResourceLibraryService(session)


# ------------------------------------------------------------------
# 角色庫
# ------------------------------------------------------------------
@router.post("/characters", response_model=GlobalCharacterRead, status_code=status.HTTP_201_CREATED)
async def create_global_character(
    payload: GlobalCharacterCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> GlobalCharacterRead:
    service = get_service(session)
    return await service.create_character(current_user.id, payload)


@router.get("/characters", response_model=List[GlobalCharacterRead])
async def list_global_characters(
    is_public: Optional[bool] = None,
    tags: Optional[List[str]] = Query(None),
    search: Optional[str] = None,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> List[GlobalCharacterRead]:
    service = get_service(session)
    return await service.list_characters(
        current_user.id,
        is_public=is_public,
        tags=tags,
        search=search,
    )


@router.put("/characters/{character_id}", response_model=GlobalCharacterRead)
async def update_global_character(
    character_id: int,
    payload: GlobalCharacterUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> GlobalCharacterRead:
    service = get_service(session)
    return await service.update_character(current_user.id, character_id, payload)


@router.delete("/characters/{character_id}", status_code=status.HTTP_200_OK)
async def delete_global_character(
    character_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> None:
    service = get_service(session)
    await service.delete_character(current_user.id, character_id)


# ------------------------------------------------------------------
# 世界觀庫
# ------------------------------------------------------------------
@router.post("/world-settings", response_model=GlobalWorldSettingRead, status_code=status.HTTP_201_CREATED)
async def create_global_world_setting(
    payload: GlobalWorldSettingCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> GlobalWorldSettingRead:
    service = get_service(session)
    return await service.create_world_setting(current_user.id, payload)


@router.get("/world-settings", response_model=List[GlobalWorldSettingRead])
async def list_global_world_settings(
    is_public: Optional[bool] = None,
    tags: Optional[List[str]] = Query(None),
    search: Optional[str] = None,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> List[GlobalWorldSettingRead]:
    service = get_service(session)
    return await service.list_world_settings(
        current_user.id,
        is_public=is_public,
        tags=tags,
        search=search,
    )


@router.put("/world-settings/{setting_id}", response_model=GlobalWorldSettingRead)
async def update_global_world_setting(
    setting_id: int,
    payload: GlobalWorldSettingUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> GlobalWorldSettingRead:
    service = get_service(session)
    return await service.update_world_setting(current_user.id, setting_id, payload)


@router.delete("/world-settings/{setting_id}", status_code=status.HTTP_200_OK)
async def delete_global_world_setting(
    setting_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> None:
    service = get_service(session)
    await service.delete_world_setting(current_user.id, setting_id)


# ------------------------------------------------------------------
# 事件資源
# ------------------------------------------------------------------
@router.post("/events", response_model=GlobalEventRead, status_code=status.HTTP_201_CREATED)
async def create_global_event(
    payload: GlobalEventCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> GlobalEventRead:
    service = get_service(session)
    return await service.create_event(current_user.id, payload)


@router.get("/events", response_model=List[GlobalEventRead])
async def list_global_events(
    is_public: Optional[bool] = None,
    tags: Optional[List[str]] = Query(None),
    search: Optional[str] = None,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> List[GlobalEventRead]:
    service = get_service(session)
    return await service.list_events(
        current_user.id,
        is_public=is_public,
        tags=tags,
        search=search,
    )


@router.put("/events/{event_id}", response_model=GlobalEventRead)
async def update_global_event(
    event_id: int,
    payload: GlobalEventUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> GlobalEventRead:
    service = get_service(session)
    return await service.update_event(current_user.id, event_id, payload)


@router.delete("/events/{event_id}", status_code=status.HTTP_200_OK)
async def delete_global_event(
    event_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> None:
    service = get_service(session)
    await service.delete_event(current_user.id, event_id)


# ------------------------------------------------------------------
# 組織資源
# ------------------------------------------------------------------
@router.post("/organizations", response_model=GlobalOrganizationRead, status_code=status.HTTP_201_CREATED)
async def create_global_organization(
    payload: GlobalOrganizationCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> GlobalOrganizationRead:
    service = get_service(session)
    return await service.create_organization(current_user.id, payload)


@router.get("/organizations", response_model=List[GlobalOrganizationRead])
async def list_global_organizations(
    is_public: Optional[bool] = None,
    tags: Optional[List[str]] = Query(None),
    search: Optional[str] = None,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> List[GlobalOrganizationRead]:
    service = get_service(session)
    return await service.list_organizations(
        current_user.id,
        is_public=is_public,
        tags=tags,
        search=search,
    )


@router.put("/organizations/{organization_id}", response_model=GlobalOrganizationRead)
async def update_global_organization(
    organization_id: int,
    payload: GlobalOrganizationUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> GlobalOrganizationRead:
    service = get_service(session)
    return await service.update_organization(current_user.id, organization_id, payload)


@router.delete("/organizations/{organization_id}", status_code=status.HTTP_200_OK)
async def delete_global_organization(
    organization_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> None:
    service = get_service(session)
    await service.delete_organization(current_user.id, organization_id)


# ------------------------------------------------------------------
# 神器資源
# ------------------------------------------------------------------
@router.post("/artifacts", response_model=GlobalArtifactRead, status_code=status.HTTP_201_CREATED)
async def create_global_artifact(
    payload: GlobalArtifactCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> GlobalArtifactRead:
    service = get_service(session)
    return await service.create_artifact(current_user.id, payload)


@router.get("/artifacts", response_model=List[GlobalArtifactRead])
async def list_global_artifacts(
    is_public: Optional[bool] = None,
    tags: Optional[List[str]] = Query(None),
    search: Optional[str] = None,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> List[GlobalArtifactRead]:
    service = get_service(session)
    return await service.list_artifacts(
        current_user.id,
        is_public=is_public,
        tags=tags,
        search=search,
    )


@router.put("/artifacts/{artifact_id}", response_model=GlobalArtifactRead)
async def update_global_artifact(
    artifact_id: int,
    payload: GlobalArtifactUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> GlobalArtifactRead:
    service = get_service(session)
    return await service.update_artifact(current_user.id, artifact_id, payload)


@router.delete("/artifacts/{artifact_id}", status_code=status.HTTP_200_OK)
async def delete_global_artifact(
    artifact_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> None:
    service = get_service(session)
    await service.delete_artifact(current_user.id, artifact_id)


# ------------------------------------------------------------------
# 專案資源關聯
# ------------------------------------------------------------------
@router.post("/link-to-project", response_model=ProjectResourceLinkRead)
async def link_resource_to_project(
    payload: LinkResourceRequest,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> ProjectResourceLinkRead:
    service = get_service(session)
    return await service.link_resource_to_project(current_user.id, payload)


@router.delete("/link-to-project")
async def unlink_resource_from_project(
    project_id: str,
    resource_type: Optional[str] = None,
    resource_id: Optional[int] = None,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> dict:
    service = get_service(session)
    removed = await service.unlink_resource_from_project(
        current_user.id,
        project_id=project_id,
        resource_type=resource_type,
        resource_id=resource_id,
    )
    return {"removed": removed}


@router.get("/project-links/{project_id}", response_model=List[ProjectResourceLinkRead])
async def list_project_links(
    project_id: str,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> List[ProjectResourceLinkRead]:
    service = get_service(session)
    return await service.list_project_links(current_user.id, project_id)
