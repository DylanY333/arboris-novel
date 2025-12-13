import datetime

import pytest

from app.schemas.resource_plan import ResourcePlanRead, ResourcePlanTokenStats
from app.services.model_council_service import ModelCouncilService
from app.services.resource_binder_service import ResourceBinderService


class _StubMeter:
    def __init__(self):
        self.captured = None

    async def record_usage(self, *, metadata=None, **kwargs):
        self.captured = metadata
        return {"metadata": metadata, **kwargs}


@pytest.mark.asyncio
async def test_model_council_records_stage_flow_and_cost_tokens():
    meter = _StubMeter()
    service = ModelCouncilService(session=None)
    service.token_meter_service = meter

    await service._record_token_usage(
        project_id="p1",
        chapter_id=1,
        provider="openai",
        model="gpt-4",
        token_prompt=10,
        token_completion=5,
        context_tokens=2,
        cost=1.23,
        briefing_meta=None,
    )

    assert meter.captured["stage"] == "orchestrator.council"
    assert meter.captured["flow"] == "council"
    assert meter.captured["total_tokens"] == 17  # 10 + 5 + 2
    assert meter.captured["cost"] == 1.23


@pytest.mark.asyncio
async def test_resource_binder_records_stage_flow_metadata():
    meter = _StubMeter()
    service = ResourceBinderService(session=None)
    service.token_meter_service = meter

    plan = ResourcePlanRead(
        id=1,
        project_id="p1",
        chapter_id=1,
        source="resource_binder",
        cast=[],
        locations=[],
        props=[],
        rules=[],
        quotes=[],
        missing_categories=[],
        resource_request=None,
        notes=None,
        toon_packet=None,
        token_stats=ResourcePlanTokenStats(
            json_chars=100,
            toon_chars=60,
            delta_chars=40,
            delta_percent=40.0,
        ),
        created_at=datetime.datetime.utcnow(),
        updated_at=datetime.datetime.utcnow(),
    )

    await service._record_token_usage("p1", 1, plan, stage="resource_plan.generate")

    assert meter.captured["stage"] == "resource_plan.generate"
    assert meter.captured["flow"] == "resource_plan"
    assert meter.captured["context_packet"]["json_chars"] == 100
    assert meter.captured["context_packet"]["toon_chars"] == 60
