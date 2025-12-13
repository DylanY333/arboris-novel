from __future__ import annotations

import pytest

from uuid import uuid4

from app.core.config import settings
from app.models.novel import NovelProject
from app.models.user import User
from app.schemas.council import CouncilAskRequest, CouncilRunRequest
from app.services.model_council_service import ModelCouncilService


async def _create_project(session):
    user = User(username=f"council_user_{uuid4().hex[:6]}", hashed_password="hashed", is_admin=True)
    session.add(user)
    await session.flush()
    project = NovelProject(id=f"proj-council-{user.id}", user_id=user.id, title="Council Demo", initial_prompt="start")
    session.add(project)
    await session.commit()
    await session.refresh(user)
    await session.refresh(project)
    return user, project


@pytest.mark.asyncio
async def test_council_preview_disabled(db_session, monkeypatch):
    user, project = await _create_project(db_session)
    service = ModelCouncilService(db_session)
    monkeypatch.setattr(settings, "enable_model_council", False)
    payload = CouncilAskRequest(project_id=project.id, chapter_id=None, topic="Test", prompt_chars=120)
    result = await service.preview_session(user.id, payload)
    assert result.enabled is False
    assert "未啟用" in result.warnings[0]


@pytest.mark.asyncio
async def test_council_preview_and_run(db_session, monkeypatch):
    user, project = await _create_project(db_session)
    service = ModelCouncilService(db_session)
    monkeypatch.setattr(settings, "enable_model_council", True)
    monkeypatch.setattr(settings, "enable_token_meter", False)
    payload = CouncilAskRequest(
        project_id=project.id,
        chapter_id=None,
        topic="Token 試算",
        prompt_chars=200,
        expected_output_words=150,
    )
    estimate = await service.preview_session(user.id, payload)
    assert estimate.enabled is True
    assert estimate.estimate is not None

    run_payload = CouncilRunRequest(
        project_id=project.id,
        topic="章節審議",
        chapter_id=None,
        prompt_chars=payload.prompt_chars,
        completion_words=payload.expected_output_words,
        decision="approved",
    )
    log = await service.run_session(user.id, run_payload)
    assert log.project_id == project.id
    assert log.decision == "approved"

    logs = await service.list_logs(user.id, project_id=project.id, chapter_id=None, limit=10, offset=0)
    assert logs.total == 1
    assert logs.items[0].id == log.id


@pytest.mark.asyncio
async def test_council_run_records_token_usage(db_session, monkeypatch):
    user, project = await _create_project(db_session)
    service = ModelCouncilService(db_session)
    monkeypatch.setattr(settings, "enable_model_council", True)
    monkeypatch.setattr(settings, "enable_token_meter", True)

    called = {}

    async def fake_record_usage(**kwargs):
        called.update(kwargs)

    monkeypatch.setattr(service.token_meter_service, "record_usage", fake_record_usage)

    run_payload = CouncilRunRequest(
        project_id=project.id,
        topic="審議記錄",
        chapter_id=None,
        prompt_chars=300,
        completion_words=200,
        provider="openai",
        model="gpt-4o-mini",
        decision="approved",
    )
    await service.run_session(user.id, run_payload)

    assert called.get("project_id") == project.id
    assert called.get("model") == "gpt-4o-mini"
    assert called.get("metadata", {}).get("stage") == "council"
