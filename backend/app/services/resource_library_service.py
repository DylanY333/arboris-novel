from __future__ import annotations

from typing import List, Optional, Sequence

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import (
    GlobalArtifact,
    GlobalCharacter,
    GlobalEvent,
    GlobalOrganization,
    GlobalWorldSetting,
    NovelProject,
)
from ..repositories.resource_library_repository import ResourceLibraryRepository
from ..schemas.resource_library import (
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

RESOURCE_TYPE_MAP = {
    "character": GlobalCharacter,
    "world_setting": GlobalWorldSetting,
    "event": GlobalEvent,
    "organization": GlobalOrganization,
    "artifact": GlobalArtifact,
}

LINK_MODES = {"copy", "reference"}


class ResourceLibraryService:
    """資源庫 CRUD 與專案資源關聯服務。"""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = ResourceLibraryRepository(session)

    # ------------------------------------------------------------------
    # 角色資源
    # ------------------------------------------------------------------
    async def create_character(self, user_id: int, payload: GlobalCharacterCreate) -> GlobalCharacterRead:
        data = payload.model_dump()
        instance = await self.repo.create_global_character(user_id=user_id, **data)
        await self.session.commit()
        return GlobalCharacterRead.model_validate(instance)

    async def list_characters(
        self,
        user_id: int,
        *,
        is_public: Optional[bool],
        tags: Optional[Sequence[str]],
        search: Optional[str],
    ) -> List[GlobalCharacterRead]:
        include_public = is_public is None or is_public
        characters = await self.repo.get_global_characters(
            user_id=user_id,
            include_public=include_public,
            is_public=is_public,
            tags=tags,
            search=search,
        )
        return [GlobalCharacterRead.model_validate(item) for item in characters]

    async def update_character(self, user_id: int, character_id: int, payload: GlobalCharacterUpdate) -> GlobalCharacterRead:
        instance = await self.repo.get_global_character(character_id)
        self._ensure_owner(instance, user_id, resource_name="角色")
        data = payload.model_dump(exclude_unset=True)
        await self.repo.update_global_character(instance, **data)
        await self.session.commit()
        return GlobalCharacterRead.model_validate(instance)

    async def delete_character(self, user_id: int, character_id: int) -> None:
        instance = await self.repo.get_global_character(character_id)
        self._ensure_owner(instance, user_id, resource_name="角色")
        await self.repo.delete_global_character(instance)
        await self.session.commit()

    # ------------------------------------------------------------------
    # 世界觀資源
    # ------------------------------------------------------------------
    async def create_world_setting(self, user_id: int, payload: GlobalWorldSettingCreate) -> GlobalWorldSettingRead:
        data = payload.model_dump()
        instance = await self.repo.create_global_world_setting(user_id=user_id, **data)
        await self.session.commit()
        return GlobalWorldSettingRead.model_validate(instance)

    async def list_world_settings(
        self,
        user_id: int,
        *,
        is_public: Optional[bool],
        tags: Optional[Sequence[str]],
        search: Optional[str],
    ) -> List[GlobalWorldSettingRead]:
        include_public = is_public is None or is_public
        settings = await self.repo.get_global_world_settings(
            user_id=user_id,
            include_public=include_public,
            is_public=is_public,
            tags=tags,
            search=search,
        )
        return [GlobalWorldSettingRead.model_validate(item) for item in settings]

    async def update_world_setting(
        self,
        user_id: int,
        setting_id: int,
        payload: GlobalWorldSettingUpdate,
    ) -> GlobalWorldSettingRead:
        instance = await self.repo.get_global_world_setting(setting_id)
        self._ensure_owner(instance, user_id, resource_name="世界觀")
        data = payload.model_dump(exclude_unset=True)
        await self.repo.update_global_world_setting(instance, **data)
        await self.session.commit()
        return GlobalWorldSettingRead.model_validate(instance)

    async def delete_world_setting(self, user_id: int, setting_id: int) -> None:
        instance = await self.repo.get_global_world_setting(setting_id)
        self._ensure_owner(instance, user_id, resource_name="世界觀")
        await self.repo.delete_global_world_setting(instance)
        await self.session.commit()

    # ------------------------------------------------------------------
    # 事件資源
    # ------------------------------------------------------------------
    async def create_event(self, user_id: int, payload: GlobalEventCreate) -> GlobalEventRead:
        data = payload.model_dump()
        instance = await self.repo.create_global_event(user_id=user_id, **data)
        await self.session.commit()
        return GlobalEventRead.model_validate(instance)

    async def list_events(
        self,
        user_id: int,
        *,
        is_public: Optional[bool],
        tags: Optional[Sequence[str]],
        search: Optional[str],
    ) -> List[GlobalEventRead]:
        include_public = is_public is None or is_public
        events = await self.repo.get_global_events(
            user_id=user_id,
            include_public=include_public,
            is_public=is_public,
            tags=tags,
            search=search,
        )
        return [GlobalEventRead.model_validate(item) for item in events]

    async def update_event(self, user_id: int, event_id: int, payload: GlobalEventUpdate) -> GlobalEventRead:
        instance = await self.repo.get_global_event(event_id)
        self._ensure_owner(instance, user_id, resource_name="事件")
        data = payload.model_dump(exclude_unset=True)
        await self.repo.update_global_event(instance, **data)
        await self.session.commit()
        return GlobalEventRead.model_validate(instance)

    async def delete_event(self, user_id: int, event_id: int) -> None:
        instance = await self.repo.get_global_event(event_id)
        self._ensure_owner(instance, user_id, resource_name="事件")
        await self.repo.delete_global_event(instance)
        await self.session.commit()

    # ------------------------------------------------------------------
    # 組織資源
    # ------------------------------------------------------------------
    async def create_organization(self, user_id: int, payload: GlobalOrganizationCreate) -> GlobalOrganizationRead:
        data = payload.model_dump()
        instance = await self.repo.create_global_organization(user_id=user_id, **data)
        await self.session.commit()
        return GlobalOrganizationRead.model_validate(instance)

    async def list_organizations(
        self,
        user_id: int,
        *,
        is_public: Optional[bool],
        tags: Optional[Sequence[str]],
        search: Optional[str],
    ) -> List[GlobalOrganizationRead]:
        include_public = is_public is None or is_public
        organizations = await self.repo.get_global_organizations(
            user_id=user_id,
            include_public=include_public,
            is_public=is_public,
            tags=tags,
            search=search,
        )
        return [GlobalOrganizationRead.model_validate(item) for item in organizations]

    async def update_organization(
        self,
        user_id: int,
        organization_id: int,
        payload: GlobalOrganizationUpdate,
    ) -> GlobalOrganizationRead:
        instance = await self.repo.get_global_organization(organization_id)
        self._ensure_owner(instance, user_id, resource_name="組織")
        data = payload.model_dump(exclude_unset=True)
        await self.repo.update_global_organization(instance, **data)
        await self.session.commit()
        return GlobalOrganizationRead.model_validate(instance)

    async def delete_organization(self, user_id: int, organization_id: int) -> None:
        instance = await self.repo.get_global_organization(organization_id)
        self._ensure_owner(instance, user_id, resource_name="組織")
        await self.repo.delete_global_organization(instance)
        await self.session.commit()

    # ------------------------------------------------------------------
    # 神器資源
    # ------------------------------------------------------------------
    async def create_artifact(self, user_id: int, payload: GlobalArtifactCreate) -> GlobalArtifactRead:
        data = payload.model_dump()
        instance = await self.repo.create_global_artifact(user_id=user_id, **data)
        await self.session.commit()
        return GlobalArtifactRead.model_validate(instance)

    async def list_artifacts(
        self,
        user_id: int,
        *,
        is_public: Optional[bool],
        tags: Optional[Sequence[str]],
        search: Optional[str],
    ) -> List[GlobalArtifactRead]:
        include_public = is_public is None or is_public
        artifacts = await self.repo.get_global_artifacts(
            user_id=user_id,
            include_public=include_public,
            is_public=is_public,
            tags=tags,
            search=search,
        )
        return [GlobalArtifactRead.model_validate(item) for item in artifacts]

    async def update_artifact(self, user_id: int, artifact_id: int, payload: GlobalArtifactUpdate) -> GlobalArtifactRead:
        instance = await self.repo.get_global_artifact(artifact_id)
        self._ensure_owner(instance, user_id, resource_name="神器")
        data = payload.model_dump(exclude_unset=True)
        await self.repo.update_global_artifact(instance, **data)
        await self.session.commit()
        return GlobalArtifactRead.model_validate(instance)

    async def delete_artifact(self, user_id: int, artifact_id: int) -> None:
        instance = await self.repo.get_global_artifact(artifact_id)
        self._ensure_owner(instance, user_id, resource_name="神器")
        await self.repo.delete_global_artifact(instance)
        await self.session.commit()

    # ------------------------------------------------------------------
    # 專案關聯
    # ------------------------------------------------------------------
    async def link_resource_to_project(
        self,
        user_id: int,
        payload: LinkResourceRequest,
    ) -> ProjectResourceLinkRead:
        project = await self._ensure_project_owner(payload.project_id, user_id)
        resource = await self._get_resource(payload.resource_type, payload.resource_id)
        self._ensure_visibility(resource, user_id)

        link_mode = (payload.link_mode or "reference").lower()
        if link_mode not in LINK_MODES:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="link_mode 只能是 copy 或 reference")

        link = await self.repo.link_resource_to_project(
            project_id=project.id,
            resource_type=payload.resource_type,
            resource_id=payload.resource_id,
            link_mode=link_mode,
            local_data=payload.local_data,
        )
        await self.session.commit()
        return ProjectResourceLinkRead.model_validate(link)

    async def unlink_resource_from_project(
        self,
        user_id: int,
        project_id: str,
        resource_type: Optional[str],
        resource_id: Optional[int],
    ) -> int:
        await self._ensure_project_owner(project_id, user_id)
        deleted = await self.repo.unlink_resource_from_project(
            project_id=project_id,
            resource_type=resource_type,
            resource_id=resource_id,
        )
        await self.session.commit()
        return deleted

    async def list_project_links(self, user_id: int, project_id: str) -> List[ProjectResourceLinkRead]:
        await self._ensure_project_owner(project_id, user_id)
        links = await self.repo.get_project_linked_resources(project_id=project_id)
        return [ProjectResourceLinkRead.model_validate(item) for item in links]

    # ------------------------------------------------------------------
    # 私有工具
    # ------------------------------------------------------------------
    def _ensure_owner(self, instance, user_id: int, resource_name: str) -> None:
        if not instance:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"{resource_name}不存在")
        if instance.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"無權操作該{resource_name}")

    async def _ensure_project_owner(self, project_id: str, user_id: int) -> NovelProject:
        project = await self.session.get(NovelProject, project_id)
        if not project:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="項目不存在")
        if project.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="無權訪問該項目")
        return project

    async def _get_resource(self, resource_type: str, resource_id: int):
        normalized = (resource_type or "").strip().lower()
        if normalized == "character":
            return await self.repo.get_global_character(resource_id)
        if normalized in {"world_setting", "world"}:
            return await self.repo.get_global_world_setting(resource_id)
        if normalized == "event":
            return await self.repo.get_global_event(resource_id)
        if normalized in {"organization", "organisation"}:
            return await self.repo.get_global_organization(resource_id)
        if normalized in {"artifact", "artefact"}:
            return await self.repo.get_global_artifact(resource_id)
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="未知的資源類型")

    def _ensure_visibility(self, resource, user_id: int) -> None:
        if not resource:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="資源不存在")
        if resource.user_id != user_id and not getattr(resource, "is_public", False):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="無權使用該資源")
