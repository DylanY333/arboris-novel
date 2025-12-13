from __future__ import annotations

import pytest

from app.models import User
from app.schemas.llm_config import LLMConfigCreate
from app.services.llm_config_service import LLMConfigService


@pytest.mark.asyncio
async def test_council_slot_aliases_normalized(db_session):
    user = User(username="council-user", hashed_password="hashed", is_admin=False)
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    service = LLMConfigService(db_session)
    payload = LLMConfigCreate(
        council_config={
            "enabled": True,
            "vote_strategy": "two_thirds",
            "models": [
                {"slot": "alpha", "model": "gpt-4o-mini", "provider": "OpenAI"},
                {"slot": "beta", "model": "claude-3-5-sonnet", "provider": "Anthropic"},
                {"slot": "gamma", "model": "deepseek-r1", "provider": "DeepSeek"},
            ],
        }
    )
    await service.upsert_config(user.id, payload)

    stored = await service.get_config(user.id)
    assert stored is not None
    assert stored.council_config is not None
    slots = {model.slot for model in stored.council_config.models}
    assert slots == {"strategist", "prosecutor", "commercial"}
    strategist = next(model for model in stored.council_config.models if model.slot == "strategist")
    assert strategist.label.startswith("策士")


@pytest.mark.asyncio
async def test_flow_overrides_normalized(db_session):
    user = User(username="flow-user", hashed_password="hashed", is_admin=False)
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    service = LLMConfigService(db_session)
    payload = LLMConfigCreate(
        llm_provider_api_key="user-key",
        flow_overrides=[
            {"flow": "concept", "model": "gpt-4o-mini"},
            {"flow": "writing", "model": "deepseek-r1", "base_url": "https://api.deepseek.com"},
            {"flow": "concept", "model": ""},  # 清除先前概念覆寫
        ],
    )
    await service.upsert_config(user.id, payload)

    stored = await service.get_config(user.id)
    assert stored is not None
    assert stored.flow_overrides is None or all(
        override.flow != "concept" for override in (stored.flow_overrides or [])
    )

    await service.upsert_config(
        user.id,
        LLMConfigCreate(
            flow_overrides=[
                {"flow": "blueprint", "model": "gpt-4.1"},
                {"flow": "writing", "model": "deepseek-r1", "base_url": "https://api.deepseek.com"},
            ]
        ),
    )
    stored = await service.get_config(user.id)
    assert stored.flow_overrides is not None
    assert [override.flow for override in stored.flow_overrides] == ["blueprint", "writing"]
