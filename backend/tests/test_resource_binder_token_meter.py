import pytest
from datetime import datetime

from app.services.resource_binder_service import ResourceBinderService
from app.schemas.resource_plan import ResourcePlanRead, ResourcePlanTokenStats


@pytest.mark.asyncio
async def test_record_token_usage_called(db_session, monkeypatch):
    service = ResourceBinderService(db_session)
    called = {}

    # 啟用 token_meter 開關，確保會觸發記錄
    monkeypatch.setattr("app.services.resource_binder_service.settings.enable_token_meter", True)

    async def fake_record_usage(**kwargs):
        called.update(kwargs)

    monkeypatch.setattr(service.token_meter_service, "record_usage", fake_record_usage)

    plan = ResourcePlanRead(
        id=1,
        project_id="proj",
        chapter_id=2,
        source="resource_binder",
        cast=[],
        locations=[],
        props=[],
        rules=[],
        quotes=[],
        missing_categories=[],
        resource_request=None,
        notes=None,
        toon_packet="{}",
        token_stats=ResourcePlanTokenStats(json_chars=1200, toon_chars=800, delta_chars=400, delta_percent=33.3),
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )

    await service._record_token_usage("proj", 2, plan, stage="resource_plan.test")

    assert called.get("project_id") == "proj"
    assert called.get("chapter_id") == 2
    assert called.get("model") == "resource-binder"
    assert called.get("cost_override") == 0.0
    assert called.get("metadata", {}).get("stage") == "resource_plan.test"


@pytest.mark.asyncio
async def test_record_token_usage_skips_without_stats(db_session, monkeypatch):
    service = ResourceBinderService(db_session)
    called = {"count": 0}

    # 開啟 token_meter，但因沒有 stats 仍應跳過
    monkeypatch.setattr("app.services.resource_binder_service.settings.enable_token_meter", True)

    async def fake_record_usage(**kwargs):
        called["count"] += 1

    monkeypatch.setattr(service.token_meter_service, "record_usage", fake_record_usage)

    plan = ResourcePlanRead(
        id=1,
        project_id="proj",
        chapter_id=2,
        source="resource_binder",
        cast=[],
        locations=[],
        props=[],
        rules=[],
        quotes=[],
        missing_categories=[],
        resource_request=None,
        notes=None,
        toon_packet="{}",
        token_stats=None,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )

    await service._record_token_usage("proj", 2, plan, stage="resource_plan.test")
    assert called["count"] == 0
