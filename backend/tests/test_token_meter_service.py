from __future__ import annotations

import pytest
from fastapi import HTTPException, status

from app.core.config import settings
from app.models import NovelProject, User
from app.schemas.token_meter import TokenEstimateRequest
from app.services.token_meter_service import TokenMeterService


@pytest.mark.asyncio
async def test_token_meter_records_usage(monkeypatch, db_session):
    monkeypatch.setattr(settings, "enable_token_meter", True)
    user = User(username="token-user", hashed_password="hashed")
    project = NovelProject(id="proj-token", title="Token Project", status="draft")
    project.owner = user
    db_session.add_all([user, project])
    await db_session.commit()

    service = TokenMeterService(db_session)
    estimate = await service.estimate_cost(
        TokenEstimateRequest(
            project_id=project.id,
            model="gpt-4o-mini",
            prompt_chars=800,
            context_chars=[400],
            expected_output_words=600,
        )
    )
    assert estimate.total_tokens > 0

    record = await service.record_usage(
        project_id=project.id,
        chapter_id=None,
        provider=estimate.provider,
        model=estimate.model,
        prompt_tokens=estimate.prompt_tokens,
        completion_tokens=estimate.completion_tokens,
        context_tokens=estimate.context_tokens,
        cost_override=estimate.cost,
        metadata={
            "stage": "test",
            "context_packet": {
                "format": "toon",
                "json_chars": 1200,
                "toon_chars": 800,
                "delta_chars": 400,
                "delta_percent": 33.3,
            },
        },
    )
    assert record.cost > 0

    summary = await service.summarize_usage(project.id)
    assert summary["total_cost"] >= record.cost
    assert summary["records"] == 1
    assert summary["context_savings"]["samples"] == 1
    assert summary["context_savings"]["delta_chars"] == 400
    # stage/flow breakdown
    assert "test" in summary["stage_breakdown"]
    assert summary["stage_breakdown"]["test"]["records"] == 1


@pytest.mark.asyncio
async def test_token_meter_list_with_stage_and_flow(monkeypatch, db_session):
    monkeypatch.setattr(settings, "enable_token_meter", True)
    user = User(username="token-user2", hashed_password="hashed")
    project = NovelProject(id="proj-token-2", title="Token Project2", status="draft")
    project.owner = user
    db_session.add_all([user, project])
    await db_session.commit()

    service = TokenMeterService(db_session)
    # create two records with different stage/flow
    for stage, flow in [("stageA", "flowX"), ("stageB", "flowY")]:
        await service.record_usage(
            project_id=project.id,
            chapter_id=None,
            provider="system",
            model="test-model",
            prompt_tokens=10,
            completion_tokens=5,
            context_tokens=0,
            metadata={"stage": stage, "flow": flow},
        )

    # filter by stage
    by_stage = await service.list_usage(
        project_id=project.id,
        chapter_id=None,
        provider=None,
        model=None,
        stage="stageA",
        flow=None,
        since=None,
        limit=10,
        offset=0,
    )
    assert len(by_stage) == 1
    assert by_stage[0].metadata.get("stage") == "stageA"

    # filter by flow
    by_flow = await service.list_usage(
        project_id=project.id,
        chapter_id=None,
        provider=None,
        model=None,
        stage=None,
        flow="flowY",
        since=None,
        limit=10,
        offset=0,
    )
    assert len(by_flow) == 1
    assert by_flow[0].metadata.get("flow") == "flowY"


@pytest.mark.asyncio
async def test_token_meter_disabled(monkeypatch, db_session):
    monkeypatch.setattr(settings, "enable_token_meter", False)
    user = User(username="token-disabled", hashed_password="hashed")
    project = NovelProject(id="proj-token-disabled", title="Disabled", status="draft")
    project.owner = user
    db_session.add_all([user, project])
    await db_session.commit()

    service = TokenMeterService(db_session)

    with pytest.raises(HTTPException) as exc:
        await service.record_usage(
            project_id=project.id,
            chapter_id=None,
            provider="openai",
            model="gpt-4o-mini",
            prompt_tokens=100,
            completion_tokens=50,
            context_tokens=0,
        )
    assert exc.value.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
