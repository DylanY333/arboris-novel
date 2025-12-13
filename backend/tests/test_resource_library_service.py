from __future__ import annotations

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.resource_library import GlobalCharacter
from app.services.resource_library_service import ResourceLibraryService
from app.schemas.resource_library import GlobalCharacterCreate, LinkResourceRequest
from app.models.user import User
from typing import Optional

from app.models.novel import NovelProject


class DummyLinkPayload(LinkResourceRequest):
    project_id: str
    resource_type: str
    resource_id: int
    link_mode: str = "reference"
    local_data: Optional[dict] = None


async def _create_user(session: AsyncSession, username: str = "tester") -> User:
    user = User(username=username, hashed_password="pwd")
    session.add(user)
    await session.flush()
    return user


async def _create_project(session: AsyncSession, user_id: int, project_id: str = "proj-1") -> NovelProject:
    project = NovelProject(id=project_id, user_id=user_id, title="Demo", initial_prompt="")
    session.add(project)
    await session.flush()
    return project


@pytest.mark.asyncio
async def test_create_character_success(db_session: AsyncSession):
    user = await _create_user(db_session)
    service = ResourceLibraryService(db_session)
    payload = GlobalCharacterCreate(name="Alice", personality="brave")
    created = await service.create_character(user.id, payload)
    assert created.name == "Alice"
    assert created.is_public is False

    stored = await db_session.get(GlobalCharacter, created.id)
    assert stored is not None
    assert stored.user_id == user.id


@pytest.mark.asyncio
async def test_link_resource_to_project_reference(db_session: AsyncSession):
    user = await _create_user(db_session, username="owner")
    project = await _create_project(db_session, user.id)
    service = ResourceLibraryService(db_session)
    character = await service.create_character(user.id, GlobalCharacterCreate(name="Bob"))

    payload = LinkResourceRequest(
        project_id=project.id,
        resource_type="character",
        resource_id=character.id,
        link_mode="reference",
        local_data=None,
    )

    link = await service.link_resource_to_project(user.id, payload)
    assert link.project_id == project.id
    assert link.resource_type == "character"
    assert link.link_mode == "reference"
