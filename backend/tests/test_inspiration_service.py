from __future__ import annotations

import pytest

from app.schemas.inspiration import InspirationEvaluateRequest, InspirationGenerateRequest
from app.services.inspiration_service import InspirationService


@pytest.mark.asyncio
async def test_generate_inspiration_draft(db_session):
    service = InspirationService(db_session)
    payload = InspirationGenerateRequest(seed_text="以夢為貨幣的文明", scope="world", strictness=0.6)
    draft = await service.generate_draft(user_id=1, payload=payload)

    assert draft.seed_text == payload.seed_text
    assert draft.world_seed.energy
    assert len(draft.archetypes) >= 1
    assert draft.skill_tree.core_system


@pytest.mark.asyncio
async def test_evaluate_inspiration(db_session):
    service = InspirationService(db_session)
    req = InspirationEvaluateRequest(seed_text="星際委員會", scope="faction", summary="多宇宙議會審議故事")
    result = await service.evaluate_idea(user_id=1, payload=req)

    assert 0.0 <= result.novelty <= 1.0
    assert result.comments
