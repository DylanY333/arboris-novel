from __future__ import annotations

import pytest
from fastapi import HTTPException, status

from app.core.config import settings
from app.models import (
    GlobalCharacter,
    GlobalWorldSetting,
    NovelBlueprint,
    NovelProject,
    ProjectResourceLink,
    User,
)
from app.schemas.resource_plan import ResourcePlanGenerateRequest
from app.services.resource_binder_service import ResourceBinderService


@pytest.mark.asyncio
async def test_resource_binder_generates_plan(db_session, monkeypatch):
    monkeypatch.setattr(settings, "enable_resource_binder", True)

    user = User(username="binder", hashed_password="hashed")
    project = NovelProject(id="proj-binder", title="資源綁定測試", status="draft")
    project.owner = user
    blueprint = NovelBlueprint(project_id=project.id, title="Test Blueprint", world_setting={"summary": "蒸汽城邦"})

    character = GlobalCharacter(user_id=0, name="林嵐", identity="巡夜者")
    world = GlobalWorldSetting(user_id=0, name="雲海城", core_rules="1. 禁忌魔法\n2. 夜禁令")

    db_session.add_all([user, project, blueprint, character, world])
    await db_session.flush()
    character.user_id = user.id
    world.user_id = user.id

    link_char = ProjectResourceLink(project_id=project.id, resource_type="character", resource_id=character.id)
    link_world = ProjectResourceLink(project_id=project.id, resource_type="world_setting", resource_id=world.id)
    db_session.add_all([link_char, link_world])
    await db_session.commit()

    service = ResourceBinderService(db_session)
    payload = ResourcePlanGenerateRequest(project_id=project.id, force_refresh=True)
    plan = await service.generate_plan(user.id, payload)

    assert plan.cast, "應該綁定至少一位角色"
    assert any(item.title == "林嵐" for item in plan.cast)
    assert plan.rules, "應該生成世界規則"

    cached = await service.generate_plan(user.id, ResourcePlanGenerateRequest(project_id=project.id))
    assert cached.id == plan.id, "未強制刷新時應復用既有計畫"


@pytest.mark.asyncio
async def test_resource_binder_disabled(monkeypatch, db_session):
    monkeypatch.setattr(settings, "enable_resource_binder", False)
    service = ResourceBinderService(db_session)

    user = User(username="disabled", hashed_password="hashed")
    project = NovelProject(id="proj-disabled", title="Disabled", status="draft")
    project.owner = user
    db_session.add_all([user, project])
    await db_session.commit()

    with pytest.raises(HTTPException) as exc:
        await service.generate_plan(user.id, ResourcePlanGenerateRequest(project_id=project.id))
    assert exc.value.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
