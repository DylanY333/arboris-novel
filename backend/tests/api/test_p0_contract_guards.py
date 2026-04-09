from __future__ import annotations

from pathlib import Path

import pytest
from fastapi import HTTPException

from app.api.routers.llm_config import read_llm_config
from app.api.routers.worldbook_engine import get_entity_context
from app.api.writingdesk_snapshot_api_v1 import _load_index
from app.schemas.user import UserInDB


@pytest.mark.anyio
async def test_llm_config_returns_editable_empty_state_when_missing() -> None:
    class _FakeService:
        async def get_config(self, _user_id: int):
            return None

    user = UserInDB(
        id=42,
        username='tester',
        email='tester@example.com',
        is_admin=False,
        must_change_password=False,
        hashed_password='x',
    )

    payload = await read_llm_config(service=_FakeService(), current_user=user)
    assert payload.user_id == 42
    assert payload.llm_provider_model is None
    assert payload.embedding_provider is None


@pytest.mark.anyio
async def test_worldbook_entity_context_route_maps_service_result() -> None:
    entity_payload = {
        'id': 7,
        'entity_type': 'character',
        'name': 'Alice',
        'slug': 'alice',
        'summary': 'Main character',
        'data': {'note': 'x'},
        'tags': ['hero'],
        'source': 'unit-test',
        'project_id': 'proj-1',
    }

    class _FakeService:
        async def get(self, _entity_id: int):
            return entity_payload

        async def get_entity_context_details(self, _entity):
            return {
                'recent_notes': ['n1'],
                'related_rag_snippets': ['s1'],
                'retrieval_provenance': {
                    'strategy': 'entity_linked',
                    'worldbook_filters_applied': True,
                    'worldbook_hints_applied': False,
                    'fallback_used': False,
                    'snippet_count': 1,
                },
            }

    user = UserInDB(
        id=1,
        username='tester',
        email='tester@example.com',
        is_admin=False,
        must_change_password=False,
        hashed_password='x',
    )

    result = await get_entity_context(entity_id=7, service=_FakeService(), current_user=user)
    assert result.entity.id == 7
    assert result.related_rag_snippets[0].text == 's1'
    assert result.retrieval_provenance.strategy == 'entity_linked'


@pytest.mark.anyio
async def test_snapshot_index_missing_returns_soft_empty_state(tmp_path: Path) -> None:
    with pytest.raises(HTTPException) as exc:
        _load_index(tmp_path, allow_missing=False)
    assert exc.value.status_code == 404

    payload = _load_index(tmp_path, allow_missing=True)
    assert payload['availability'] == 'missing'
    assert payload['snapshots'] == []
