import asyncio

import pytest

from app.schemas.inspiration import InspirationDraft, WorldSeed
from app.services.inspiration_service import InspirationService


class _StubMeter:
    def __init__(self):
        self.captured = []

    async def record_usage(self, *, metadata=None, **kwargs):
        self.captured.append(metadata or {})


@pytest.mark.asyncio
async def test_inspiration_meter_metadata_has_stage_and_flow():
    meter = _StubMeter()
    service = InspirationService(session=None)
    service.token_meter_service = meter

    draft = InspirationDraft(
        seed_text="燃燒的天空",
        scope="world",
        strictness=0.5,
        world_seed=WorldSeed(
            energy="magic",
            religion="sun cult",
            politics="city states",
            climate="arid",
            technology="bronze",
            time_rules="cyclical",
        ),
        archetypes=[],
        skill_tree={"core_system": "runes", "branches": []},
        geo_assets=[],
        artifacts=[],
        factions=[],
        resource_context=[],
        material_context=[],
        generated_at="2024-01-01T00:00:00Z",
    )

    await service._record_generation_stats("p1", draft)
    await service._record_adopt_stats("p1", draft, nodes_count=3)

    assert len(meter.captured) == 2
    for meta in meter.captured:
        assert meta["flow"] == "inspiration"
        assert meta["stage"] in ("inspiration.generate", "inspiration.adopt")
        assert meta["cost"] == 0.0
        assert meta["total_tokens"] == 0
