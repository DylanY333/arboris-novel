from __future__ import annotations

from typing import Iterable, Optional, Sequence

from sqlalchemy import delete, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import (
    GlobalArtifact,
    GlobalCharacter,
    GlobalEvent,
    GlobalOrganization,
    GlobalWorldSetting,
    NovelImport,
    ProjectResourceLink,
)


class ResourceLibraryRepository:
    """资源库与项目关联的集中数据访问层。"""

    def __init__(self, session: AsyncSession):
        self.session = session

    # ------------------------------------------------------------------
    # 角色资源
    # ------------------------------------------------------------------
    async def create_global_character(self, **data) -> GlobalCharacter:
        character = GlobalCharacter(**data)
        self.session.add(character)
        await self.session.flush()
        return character

    async def get_global_character(self, character_id: int) -> Optional[GlobalCharacter]:
        return await self.session.get(GlobalCharacter, character_id)

    async def get_global_characters(
        self,
        *,
        user_id: Optional[int] = None,
        include_public: bool = False,
        is_public: Optional[bool] = None,
        tags: Optional[Sequence[str]] = None,
        search: Optional[str] = None,
    ) -> list[GlobalCharacter]:
        stmt = select(GlobalCharacter)
        filters = []

        if user_id is not None:
            if include_public:
                filters.append(or_(GlobalCharacter.user_id == user_id, GlobalCharacter.is_public.is_(True)))
            else:
                filters.append(GlobalCharacter.user_id == user_id)

        if is_public is not None:
            filters.append(GlobalCharacter.is_public.is_(is_public))

        if search:
            pattern = f"%{search.strip()}%"
            filters.append(GlobalCharacter.name.ilike(pattern))

        if filters:
            stmt = stmt.where(*filters)

        stmt = stmt.order_by(GlobalCharacter.updated_at.desc())
        result = await self.session.execute(stmt)
        records = list(result.scalars().all())

        if tags:
            records = [item for item in records if self._contains_tags(item.tags, tags)]

        return records

    async def update_global_character(self, character: GlobalCharacter, **data) -> GlobalCharacter:
        for key, value in data.items():
            if hasattr(character, key):
                setattr(character, key, value)
        await self.session.flush()
        return character

    async def delete_global_character(self, character: GlobalCharacter) -> None:
        await self.session.delete(character)

    # ------------------------------------------------------------------
    # 世界观资源
    # ------------------------------------------------------------------
    async def create_global_world_setting(self, **data) -> GlobalWorldSetting:
        setting = GlobalWorldSetting(**data)
        self.session.add(setting)
        await self.session.flush()
        return setting

    async def get_global_world_setting(self, setting_id: int) -> Optional[GlobalWorldSetting]:
        return await self.session.get(GlobalWorldSetting, setting_id)

    async def get_global_world_settings(
        self,
        *,
        user_id: Optional[int] = None,
        include_public: bool = False,
        is_public: Optional[bool] = None,
        tags: Optional[Sequence[str]] = None,
        search: Optional[str] = None,
    ) -> list[GlobalWorldSetting]:
        stmt = select(GlobalWorldSetting)
        filters = []

        if user_id is not None:
            if include_public:
                filters.append(or_(GlobalWorldSetting.user_id == user_id, GlobalWorldSetting.is_public.is_(True)))
            else:
                filters.append(GlobalWorldSetting.user_id == user_id)

        if is_public is not None:
            filters.append(GlobalWorldSetting.is_public.is_(is_public))

        if search:
            pattern = f"%{search.strip()}%"
            filters.append(GlobalWorldSetting.name.ilike(pattern))

        if filters:
            stmt = stmt.where(*filters)

        stmt = stmt.order_by(GlobalWorldSetting.updated_at.desc())
        result = await self.session.execute(stmt)
        records = list(result.scalars().all())

        if tags:
            records = [item for item in records if self._contains_tags(item.tags, tags)]

        return records

    async def update_global_world_setting(self, setting: GlobalWorldSetting, **data) -> GlobalWorldSetting:
        for key, value in data.items():
            if hasattr(setting, key):
                setattr(setting, key, value)
        await self.session.flush()
        return setting

    async def delete_global_world_setting(self, setting: GlobalWorldSetting) -> None:
        await self.session.delete(setting)

    # ------------------------------------------------------------------
    # 事件資源
    # ------------------------------------------------------------------
    async def create_global_event(self, **data) -> GlobalEvent:
        event = GlobalEvent(**data)
        self.session.add(event)
        await self.session.flush()
        return event

    async def get_global_event(self, event_id: int) -> Optional[GlobalEvent]:
        return await self.session.get(GlobalEvent, event_id)

    async def get_global_events(
        self,
        *,
        user_id: Optional[int] = None,
        include_public: bool = False,
        is_public: Optional[bool] = None,
        tags: Optional[Sequence[str]] = None,
        search: Optional[str] = None,
    ) -> list[GlobalEvent]:
        stmt = select(GlobalEvent)
        filters = []

        if user_id is not None:
            if include_public:
                filters.append(or_(GlobalEvent.user_id == user_id, GlobalEvent.is_public.is_(True)))
            else:
                filters.append(GlobalEvent.user_id == user_id)

        if is_public is not None:
            filters.append(GlobalEvent.is_public.is_(is_public))

        if search:
            pattern = f"%{search.strip()}%"
            filters.append(GlobalEvent.name.ilike(pattern))

        if filters:
            stmt = stmt.where(*filters)

        stmt = stmt.order_by(GlobalEvent.updated_at.desc())
        result = await self.session.execute(stmt)
        records = list(result.scalars().all())

        if tags:
            records = [item for item in records if self._contains_tags(item.tags, tags)]

        return records

    async def update_global_event(self, event: GlobalEvent, **data) -> GlobalEvent:
        for key, value in data.items():
            if hasattr(event, key):
                setattr(event, key, value)
        await self.session.flush()
        return event

    async def delete_global_event(self, event: GlobalEvent) -> None:
        await self.session.delete(event)

    # ------------------------------------------------------------------
    # 組織資源
    # ------------------------------------------------------------------
    async def create_global_organization(self, **data) -> GlobalOrganization:
        organization = GlobalOrganization(**data)
        self.session.add(organization)
        await self.session.flush()
        return organization

    async def get_global_organization(self, organization_id: int) -> Optional[GlobalOrganization]:
        return await self.session.get(GlobalOrganization, organization_id)

    async def get_global_organizations(
        self,
        *,
        user_id: Optional[int] = None,
        include_public: bool = False,
        is_public: Optional[bool] = None,
        tags: Optional[Sequence[str]] = None,
        search: Optional[str] = None,
    ) -> list[GlobalOrganization]:
        stmt = select(GlobalOrganization)
        filters = []

        if user_id is not None:
            if include_public:
                filters.append(or_(GlobalOrganization.user_id == user_id, GlobalOrganization.is_public.is_(True)))
            else:
                filters.append(GlobalOrganization.user_id == user_id)

        if is_public is not None:
            filters.append(GlobalOrganization.is_public.is_(is_public))

        if search:
            pattern = f"%{search.strip()}%"
            filters.append(GlobalOrganization.name.ilike(pattern))

        if filters:
            stmt = stmt.where(*filters)

        stmt = stmt.order_by(GlobalOrganization.updated_at.desc())
        result = await self.session.execute(stmt)
        records = list(result.scalars().all())

        if tags:
            records = [item for item in records if self._contains_tags(item.tags, tags)]

        return records

    async def update_global_organization(self, organization: GlobalOrganization, **data) -> GlobalOrganization:
        for key, value in data.items():
            if hasattr(organization, key):
                setattr(organization, key, value)
        await self.session.flush()
        return organization

    async def delete_global_organization(self, organization: GlobalOrganization) -> None:
        await self.session.delete(organization)

    # ------------------------------------------------------------------
    # 神器 / 物品資源
    # ------------------------------------------------------------------
    async def create_global_artifact(self, **data) -> GlobalArtifact:
        artifact = GlobalArtifact(**data)
        self.session.add(artifact)
        await self.session.flush()
        return artifact

    async def get_global_artifact(self, artifact_id: int) -> Optional[GlobalArtifact]:
        return await self.session.get(GlobalArtifact, artifact_id)

    async def get_global_artifacts(
        self,
        *,
        user_id: Optional[int] = None,
        include_public: bool = False,
        is_public: Optional[bool] = None,
        tags: Optional[Sequence[str]] = None,
        search: Optional[str] = None,
    ) -> list[GlobalArtifact]:
        stmt = select(GlobalArtifact)
        filters = []

        if user_id is not None:
            if include_public:
                filters.append(or_(GlobalArtifact.user_id == user_id, GlobalArtifact.is_public.is_(True)))
            else:
                filters.append(GlobalArtifact.user_id == user_id)

        if is_public is not None:
            filters.append(GlobalArtifact.is_public.is_(is_public))

        if search:
            pattern = f"%{search.strip()}%"
            filters.append(GlobalArtifact.name.ilike(pattern))

        if filters:
            stmt = stmt.where(*filters)

        stmt = stmt.order_by(GlobalArtifact.updated_at.desc())
        result = await self.session.execute(stmt)
        records = list(result.scalars().all())

        if tags:
            records = [item for item in records if self._contains_tags(item.tags, tags)]

        return records

    async def update_global_artifact(self, artifact: GlobalArtifact, **data) -> GlobalArtifact:
        for key, value in data.items():
            if hasattr(artifact, key):
                setattr(artifact, key, value)
        await self.session.flush()
        return artifact

    async def delete_global_artifact(self, artifact: GlobalArtifact) -> None:
        await self.session.delete(artifact)

    # ------------------------------------------------------------------
    # 项目资源关联
    # ------------------------------------------------------------------
    async def link_resource_to_project(
        self,
        *,
        project_id: str,
        resource_type: str,
        resource_id: int,
        link_mode: str = "reference",
        local_data: Optional[dict] = None,
    ) -> ProjectResourceLink:
        stmt = select(ProjectResourceLink).where(
            ProjectResourceLink.project_id == project_id,
            ProjectResourceLink.resource_type == resource_type,
            ProjectResourceLink.resource_id == resource_id,
        )
        existing = await self.session.execute(stmt)
        link = existing.scalars().first()

        if link:
            link.link_mode = link_mode or link.link_mode
            if local_data is not None:
                link.local_data = local_data
        else:
            link = ProjectResourceLink(
                project_id=project_id,
                resource_type=resource_type,
                resource_id=resource_id,
                link_mode=link_mode or "reference",
                local_data=local_data,
            )
            self.session.add(link)

        await self.session.flush()
        return link

    async def unlink_resource_from_project(
        self,
        *,
        project_id: str,
        resource_type: Optional[str] = None,
        resource_id: Optional[int] = None,
    ) -> int:
        stmt = delete(ProjectResourceLink).where(ProjectResourceLink.project_id == project_id)
        if resource_type:
            stmt = stmt.where(ProjectResourceLink.resource_type == resource_type)
        if resource_id is not None:
            stmt = stmt.where(ProjectResourceLink.resource_id == resource_id)

        result = await self.session.execute(stmt)
        return result.rowcount or 0

    async def get_project_linked_resources(
        self,
        *,
        project_id: str,
        resource_type: Optional[str] = None,
    ) -> list[ProjectResourceLink]:
        stmt = select(ProjectResourceLink).where(ProjectResourceLink.project_id == project_id)
        if resource_type:
            stmt = stmt.where(ProjectResourceLink.resource_type == resource_type)
        stmt = stmt.order_by(ProjectResourceLink.created_at.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    # ------------------------------------------------------------------
    # 小说导入记录
    # ------------------------------------------------------------------
    async def create_novel_import(self, **data) -> NovelImport:
        data.setdefault("progress_percent", 0)
        data.setdefault("current_chunk", 0)
        data.setdefault("total_chunks", 0)
        record = NovelImport(**data)
        self.session.add(record)
        await self.session.flush()
        return record

    async def get_novel_import(self, import_id: int) -> Optional[NovelImport]:
        return await self.session.get(NovelImport, import_id)

    async def list_novel_imports(self, user_id: int) -> list[NovelImport]:
        stmt = (
            select(NovelImport)
            .where(NovelImport.user_id == user_id)
            .order_by(NovelImport.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def list_imports_by_status(self, *, statuses: list[str]) -> list[NovelImport]:
        stmt = (
            select(NovelImport)
            .where(NovelImport.extraction_status.in_(statuses))
            .order_by(NovelImport.created_at.desc())
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def update_novel_import(self, record: NovelImport, **data) -> NovelImport:
        for key, value in data.items():
            if hasattr(record, key):
                setattr(record, key, value)
        await self.session.flush()
        return record

    # ------------------------------------------------------------------
    # 工具
    # ------------------------------------------------------------------
    @staticmethod
    def _contains_tags(resource_tags: Optional[Sequence[str]], expected: Sequence[str]) -> bool:
        if not resource_tags:
            return False
        resource_set = {tag.strip().lower() for tag in resource_tags if tag}
        target = {tag.strip().lower() for tag in expected if tag}
        if not target:
            return True
        return target.issubset(resource_set)
