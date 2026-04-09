from __future__ import annotations

from pathlib import Path

import pytest

from app.data.prompt_blueprints import PROMPT_BLUEPRINTS
from app.models.prompt import Prompt
from app.services.prompt_service import PROMPTS_DIR, PromptService
from app.schemas.prompt import PromptCreate, PromptUpdate


@pytest.mark.asyncio
async def test_prompt_versioning(db_session):
    service = PromptService(db_session)

    created = await service.create_prompt(
        PromptCreate(name="demo", title="Demo", content="First version"),
        created_by="tester",
    )

    versions = await service.list_versions(created.id)
    assert len(versions) == 1
    assert versions[0].version == 1
    assert versions[0].content == "First version"

    updated = await service.update_prompt(
        created.id,
        PromptUpdate(content="Second version"),
        updated_by="tester",
    )

    assert updated.content == "Second version"
    versions = await service.list_versions(created.id)
    assert len(versions) == 2
    assert versions[0].version == 2
    assert versions[0].content == "Second version"

    restored = await service.restore_version(created.id, 1, operator="tester")
    assert restored is not None
    assert restored.content == "First version"

    # restore should create a new version record as最新
    versions = await service.list_versions(created.id)
    assert versions[0].version == 3
    assert versions[0].content == "First version"

    # ensure prompt table updated
    stored = await db_session.get(Prompt, created.id)
    assert stored is not None
    assert stored.content == "First version"


@pytest.mark.asyncio
async def test_prompt_default_restore(db_session):
    service = PromptService(db_session)

    prompts = await service.list_prompts()
    concept = next((item for item in prompts if item.name == "concept"), None)
    assert concept is not None
    assert concept.default_status is not None
    assert concept.default_status.has_default is True

    default_payload = await service.get_default_content(concept.id)
    assert default_payload["content"]

    await service.update_prompt(
        concept.id,
        PromptUpdate(content="Custom override"),
        updated_by="tester",
    )

    overridden = await service.get_prompt_by_id(concept.id)
    assert overridden is not None
    assert overridden.content == "Custom override"
    prompts = await service.list_prompts()
    concept_updated = next((item for item in prompts if item.id == concept.id), None)
    assert concept_updated is not None
    assert concept_updated.default_status is not None
    assert concept_updated.default_status.in_sync is False

    restored = await service.reset_to_default(concept.id, operator="tester")
    assert restored.content == default_payload["content"]
    refreshed = await service.get_prompt_by_id(concept.id)
    assert refreshed.default_status is not None
    assert refreshed.default_status.in_sync is True


def test_all_prompt_blueprints_exist_in_runtime_root():
    missing = [entry["filename"] for entry in PROMPT_BLUEPRINTS if not (PROMPTS_DIR / entry["filename"]).is_file()]
    assert missing == []
