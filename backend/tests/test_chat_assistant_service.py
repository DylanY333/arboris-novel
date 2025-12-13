from __future__ import annotations

from datetime import datetime

import pytest

from app.core.config import settings
from app.schemas.chat_assistant import ChatAssistantCommand
from app.schemas.resource_plan import ResourcePlanItem, ResourcePlanRead
from app.services.chat_assistant_service import ChatAssistantService


@pytest.mark.asyncio
async def test_chat_assistant_token_summary(db_session, monkeypatch):
    service = ChatAssistantService(db_session)

    async def fake_ensure_project(project_id, user_id):
        return None

    async def fake_summary(project_id):
        return {
            "total_cost": 12.34,
            "monthly_cost": 5.67,
            "total_tokens": 1000,
            "monthly_tokens": 400,
            "records": 3,
            "budget": None,
        }

    monkeypatch.setattr(service.novel_service, "ensure_project_owner", fake_ensure_project)
    monkeypatch.setattr(service.token_meter_service, "summarize_usage", fake_summary)
    monkeypatch.setattr(settings, "enable_token_meter", True)
    monkeypatch.setattr(settings, "token_meter_currency", "USD")

    payload = ChatAssistantCommand(project_id="demo", message="幫我看 token 成本")
    response = await service.execute(user_id=1, payload=payload)

    assert response.intent == "token_summary"
    assert "12.3400 USD" in response.summary
    assert response.payload["total_tokens"] == 1000


@pytest.mark.asyncio
async def test_chat_assistant_evaluation_summary(db_session, monkeypatch):
    service = ChatAssistantService(db_session)

    async def fake_ensure_project(project_id, user_id):
        return None

    async def fake_list_recent(project_id, user_id, chapter_id=None, limit=5):
        return [
            {
                "chapter_id": 10,
                "chapter_number": 5,
                "decision": "approve",
                "feedback": "良好的節奏",
                "score": 0.9,
                "created_at": datetime.utcnow().isoformat(),
            }
        ]

    monkeypatch.setattr(service.novel_service, "ensure_project_owner", fake_ensure_project)
    monkeypatch.setattr(service.novel_service, "list_recent_evaluations", fake_list_recent)

    payload = ChatAssistantCommand(project_id="proj", message="請給我最新評估報告")
    response = await service.execute(user_id=7, payload=payload)

    assert response.intent == "evaluation_summary"
    assert "第 5 章" in response.summary
    assert len(response.payload["evaluations"]) == 1


@pytest.mark.asyncio
async def test_chat_assistant_resource_plan(db_session, monkeypatch):
    service = ChatAssistantService(db_session)

    async def fake_ensure_project(project_id, user_id):
        return None

    async def fake_generate_plan(user_id, request):
        now = datetime.utcnow()
        return ResourcePlanRead(
            id=1,
            project_id=request.project_id,
            chapter_id=request.chapter_id,
            source="resource_binder",
            cast=[ResourcePlanItem(title="主角", summary="勇者")],
            locations=[ResourcePlanItem(title="城堡")],
            props=[],
            rules=[],
            quotes=[],
            missing_categories=[],
            resource_request=None,
            notes=None,
            created_at=now,
            updated_at=now,
        )

    monkeypatch.setattr(service.novel_service, "ensure_project_owner", fake_ensure_project)
    monkeypatch.setattr(service.resource_binder_service, "generate_plan", fake_generate_plan)

    payload = ChatAssistantCommand(project_id="proj", chapter_id=2, message="生成資源計畫")
    response = await service.execute(user_id=3, payload=payload)

    assert response.intent == "resource_plan"
    assert "角色 1" in response.summary
    assert len(response.payload["cast"]) == 1


@pytest.mark.asyncio
async def test_chat_assistant_batch_status(db_session, monkeypatch):
    service = ChatAssistantService(db_session)

    class DummyJob:
        def __init__(self, job_id: int, status: str):
            self.id = job_id
            self.job_type = "material"
            self.status = status
            self.total_items = 4
            self.processed_items = 2
            self.success_count = 2
            self.fail_count = 0
            self.created_at = datetime.utcnow()

    class DummyItem:
        def __init__(self, filename: str, status: str, seq: int):
            self.filename = filename
            self.status = status
            self.error_message = None
            self.sequence_no = seq

    async def fake_list_jobs(user_id):
        return [DummyJob(11, "processing")]

    async def fake_list_items(job_id, limit=5):
        return [DummyItem("foo.txt", "completed", 1)]

    monkeypatch.setattr(service.batch_job_service, "list_jobs", fake_list_jobs)
    monkeypatch.setattr(service.batch_job_service, "list_items", fake_list_items)

    payload = ChatAssistantCommand(project_id=None, message="batch status")
    response = await service.execute(user_id=9, payload=payload)

    assert response.intent == "batch_status"
    assert "任務 #11" in response.summary
    assert response.payload["jobs"][0]["id"] == 11
