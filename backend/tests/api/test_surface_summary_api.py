from __future__ import annotations

import json
from pathlib import Path

import httpx
import pytest
from fastapi import FastAPI

from app.api.routers import dashboard_summary, home_summary
from app.models import BatchJob, LLMConfig, NovelImport, NovelProject, UpdateLog, User
from app.schemas.user import UserInDB
from app.services.surface_summary_service import SurfaceSummaryService


def _write_index(root: Path, payload: dict) -> None:
    index_path = root / 'data' / 'snapshots' / 'snapshot_index.json'
    index_path.parent.mkdir(parents=True, exist_ok=True)
    index_path.write_text(json.dumps(payload), encoding='utf-8')


@pytest.mark.anyio
async def test_home_summary_returns_resume_target_and_recent_items(db_session, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    user = User(username='home-user', hashed_password='hashed', is_admin=False)
    project = NovelProject(id='proj-home', user_id=1, title='Home Project', initial_prompt='seed')
    log = UpdateLog(content='Ship it')
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)
    project.user_id = user.id
    db_session.add_all([project, log])
    await db_session.commit()

    _write_index(
        tmp_path,
        {
            'version': 'v1',
            'snapshots': [
                {
                    'snapshot_id': 'snap-home',
                    'snapshot_sha256': 'sha-home',
                    'created_at': '2025-01-03T00:00:00Z',
                    'relative_path': 'data/snapshots/snap-home.json',
                    'producer_task_id': 'NS-PE-911-E2E-FullLoop-v1',
                    'project_id': 'proj-home',
                    'chapter_id': 7,
                    'route_hint': '/writing-desk',
                }
            ],
        },
    )

    app = FastAPI()
    app.include_router(home_summary.router)
    service = SurfaceSummaryService(db_session)

    async def _service_override() -> SurfaceSummaryService:
        return service

    async def _user_override() -> UserInDB:
        return UserInDB(
            id=user.id,
            username=user.username,
            email=None,
            is_admin=False,
            must_change_password=False,
            hashed_password='hashed',
        )

    app.dependency_overrides[home_summary.get_surface_summary_service] = _service_override
    app.dependency_overrides[home_summary.get_current_user] = _user_override

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url='http://testserver') as client:
        response = await client.get('/api/home/summary')

    assert response.status_code == 200
    payload = response.json()
    assert payload['resume_target']['project_id'] == 'proj-home'
    assert payload['resume_target']['chapter_id'] == 7
    assert payload['resume_target']['path'] == '/writing-desk'
    assert payload['recent_projects'][0]['id'] == 'proj-home'
    assert payload['update_logs'][0]['content'] == 'Ship it'
    assert payload['surface_flags']['chat_assistant'] is True


@pytest.mark.anyio
async def test_dashboard_summary_returns_operational_flags(db_session):
    user = User(username='dashboard-user', hashed_password='hashed', is_admin=False)
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    db_session.add(
        LLMConfig(
            user_id=user.id,
            llm_provider_model='gpt-4o-mini',
            llm_provider_url='https://example.com',
            llm_provider_api_key='secret',
        )
    )
    db_session.add(
        NovelImport(
            user_id=user.id,
            project_id=None,
            filename='novel.txt',
            file_size=128,
            file_format='txt',
            extraction_status='processing',
        )
    )
    db_session.add(
        BatchJob(
            user_id=user.id,
            job_type='novel',
            status='queued',
            total_items=1,
            processed_items=0,
            success_count=0,
            fail_count=0,
        )
    )
    await db_session.commit()

    app = FastAPI()
    app.include_router(dashboard_summary.router)
    service = SurfaceSummaryService(db_session)

    async def _service_override() -> SurfaceSummaryService:
        return service

    async def _user_override() -> UserInDB:
        return UserInDB(
            id=user.id,
            username=user.username,
            email=None,
            is_admin=False,
            must_change_password=False,
            hashed_password='hashed',
        )

    app.dependency_overrides[dashboard_summary.get_surface_summary_service] = _service_override
    app.dependency_overrides[dashboard_summary.get_current_user] = _user_override

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url='http://testserver') as client:
        response = await client.get('/api/dashboard/summary')

    assert response.status_code == 200
    payload = response.json()
    assert payload['llm_config_ready'] is True
    assert payload['latest_imports'][0]['filename'] == 'novel.txt'
    assert payload['active_batch_jobs'][0]['status'] == 'queued'
    assert payload['rag_debug_v3_available'] is True
    assert payload['story_engine_available'] is True
    assert payload['writing_desk_available'] is True


@pytest.mark.anyio
async def test_home_summary_handles_empty_state(db_session, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    user = User(username='empty-home-user', hashed_password='hashed', is_admin=False)
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    app = FastAPI()
    app.include_router(home_summary.router)
    service = SurfaceSummaryService(db_session)

    async def _service_override() -> SurfaceSummaryService:
        return service

    async def _user_override() -> UserInDB:
        return UserInDB(
            id=user.id,
            username=user.username,
            email=None,
            is_admin=False,
            must_change_password=False,
            hashed_password='hashed',
        )

    app.dependency_overrides[home_summary.get_surface_summary_service] = _service_override
    app.dependency_overrides[home_summary.get_current_user] = _user_override

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url='http://testserver') as client:
        response = await client.get('/api/home/summary')

    assert response.status_code == 200
    payload = response.json()
    assert payload['resume_target'] is None
    assert payload['recent_projects'] == []
    assert payload['recent_snapshots'] == []
    assert isinstance(payload['update_logs'], list)
