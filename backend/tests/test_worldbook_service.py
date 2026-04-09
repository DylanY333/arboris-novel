from __future__ import annotations

import pytest

from app.schemas.rag_unified import RAGHitUnified, RAGSearchResponseUnified
from app.schemas.worldbook import WorldbookEntityCreate
from app.services import worldbook_service as worldbook_service_module
from app.services.worldbook_service import WorldbookService


@pytest.mark.asyncio
async def test_get_context_groups_project_entities_from_repository(db_session):
    service = WorldbookService(db_session)

    await service.create(
        WorldbookEntityCreate(
            project_id="proj-1",
            entity_type="world",
            name="赤潮航港",
            summary="封港中的航港",
            tags=["港口", "赤潮"],
        )
    )
    await service.create(
        WorldbookEntityCreate(
            project_id="proj-1",
            entity_type="character",
            name="沈潮生",
            summary="盯著名冊的人",
            tags=["主角"],
        )
    )
    await service.create(
        WorldbookEntityCreate(
            project_id="proj-1",
            entity_type="item",
            name="黃銅潮圖",
            summary="會惹出命案的圖",
            tags=["道具"],
        )
    )
    await service.create(
        WorldbookEntityCreate(
            project_id="proj-1",
            entity_type="event",
            name="封港夜",
            summary="所有人都睡不著的一夜",
            tags=["事件"],
        )
    )
    await service.create(
        WorldbookEntityCreate(
            project_id="proj-2",
            entity_type="world",
            name="不應出現在上下文的別專案世界",
            summary="隔離測試",
            tags=["隔離"],
        )
    )
    await db_session.commit()

    ctx = await service.get_context(project_id="proj-1")

    assert [item["name"] for item in ctx["world_entities"]] == ["赤潮航港"]
    assert [item["name"] for item in ctx["characters"]] == ["沈潮生"]
    assert [item["name"] for item in ctx["items"]] == ["黃銅潮圖"]
    assert [item["name"] for item in ctx["events"]] == ["封港夜"]
    assert ctx["novel_memory"]["character_states"] == {}
    assert ctx["novel_memory"]["open_loops"] == []
    assert ctx["novel_memory"]["resolved_loops"] == []


@pytest.mark.asyncio
async def test_get_context_without_project_id_is_empty(db_session):
    service = WorldbookService(db_session)

    ctx = await service.get_context(project_id=None)

    assert ctx["world_entities"] == []
    assert ctx["characters"] == []
    assert ctx["items"] == []
    assert ctx["events"] == []


@pytest.mark.asyncio
async def test_get_entity_context_details_uses_entity_notes_and_rag_snippets(db_session, monkeypatch):
    calls = []

    class FakeRagEngineService:
        def __init__(self, session):
            self.session = session

        async def search(self, payload):
            calls.append(payload)
            assert payload.project_id == "proj-1"
            assert payload.keyword == "阮霧燈"
            assert payload.top_k == 3
            if payload.worldbook_filters is not None:
                return RAGSearchResponseUnified(
                    hits=[],
                    page=1,
                    page_size=3,
                    total=0,
                    has_more=False,
                    query=payload.query,
                )
            return RAGSearchResponseUnified(
                hits=[
                    RAGHitUnified(doc_id="doc-1", content="她先盯著撒謊的人。", text="她先盯著撒謊的人。"),
                    RAGHitUnified(doc_id="doc-2", content="碼頭的風聲比口供更早變調。", text="碼頭的風聲比口供更早變調。"),
                ],
                page=1,
                page_size=3,
                total=2,
                has_more=False,
                query=payload.query,
            )

    monkeypatch.setattr(worldbook_service_module, "RagEngineService", FakeRagEngineService)

    service = WorldbookService(db_session)
    entity = await service.create(
        WorldbookEntityCreate(
            project_id="proj-1",
            entity_type="character",
            name="阮霧燈",
            summary="先拆穿貪心再談交易的人",
            tags=["主角", "審訊"],
            data={
                "notes": "她從不把沉默當成安全。",
                "world_meta": {"notes": "碼頭上的人都知道她會先聽破綻。"},
                "rumors": ["有人說她能從貨單看出心虛。"],
            },
        )
    )
    await db_session.commit()

    details = await service.get_entity_context_details(entity)

    assert details["recent_notes"] == [
        "她從不把沉默當成安全。",
        "碼頭上的人都知道她會先聽破綻。",
        "有人說她能從貨單看出心虛。",
    ]
    assert details["related_rag_snippets"] == [
        "她先盯著撒謊的人。",
        "碼頭的風聲比口供更早變調。",
    ]
    assert details["retrieval_provenance"] == {
        "strategy": "hint_fallback",
        "worldbook_filters_applied": True,
        "worldbook_hints_applied": True,
        "fallback_used": True,
        "snippet_count": 2,
    }
    assert len(calls) == 2
    assert calls[0].worldbook_filters is not None
    assert calls[0].worldbook_filters.entity_ids == [str(entity.id)]
    assert calls[0].worldbook_filters.character_ids == [str(entity.id)]
    assert calls[1].worldbook_filters is None
    assert calls[1].worldbook_hints is not None
    assert calls[1].worldbook_hints.entity_ids == [str(entity.id)]
    assert sorted(calls[1].worldbook_hints.tags or []) == ["主角", "審訊"]
