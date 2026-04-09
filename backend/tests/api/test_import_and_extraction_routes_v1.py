from __future__ import annotations

import json

import pytest
from fastapi import FastAPI
from httpx import ASGITransport, AsyncClient

from app.api.routers import import_and_extraction as import_router
from app.core.dependencies import get_current_user
from app.db.session import get_session
from app.models.user import User
from app.schemas.rag import DocumentIngestionReport, IngestionReport
from app.schemas.resource_library import ExtractionOptions
from app.schemas.user import UserInDB
from app.services.extraction_orchestrator_service import ExtractionPlan, ExtractionTaskPlan


def _build_import_app(*, session, user_id: int) -> FastAPI:
    app = FastAPI()
    app.include_router(import_router.router)

    async def override_get_session():
        yield session

    def override_current_user() -> UserInDB:
        return UserInDB(
            id=user_id,
            username="import-route-user",
            email="import@example.com",
            is_admin=False,
            must_change_password=False,
            hashed_password="hashed",
        )

    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[get_current_user] = override_current_user
    return app


@pytest.mark.asyncio
async def test_import_routes_prove_manual_author_closure(db_session, monkeypatch):
    user = User(username="route_user", hashed_password="hashed")
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    app = _build_import_app(session=db_session, user_id=user.id)

    plan = ExtractionPlan(
        chunks=("chunk-1",),
        chunk_hashes=["hash-1"],
        tasks=[ExtractionTaskPlan(dimension="characters", prompt_name="character_extraction", total_chunks=1, cached_chunks=0)],
    )

    async def fake_build_plan(self, text, options):
        return plan

    async def fake_execute_plan(
        self,
        plan_obj,
        *,
        text,
        user_id,
        progress_callback,
        dimension_callback=None,
        project_id=None,
        chapter_id=None,
    ):
        payload = {"characters": [{"name": "橋上的人"}]}
        if dimension_callback:
            await dimension_callback("characters", "started", None, None)
            await dimension_callback("characters", "completed", payload["characters"], None)
        return payload

    async def fake_run_ingest_pipeline(documents, *, project_id=None, novel_id=None):
        return IngestionReport(
            project_id=project_id,
            novel_id=novel_id,
            total_documents=len(documents),
            total_chunks=len(documents),
            total_embedded=len(documents),
            total_from_cache=0,
            total_skipped_duplicate=0,
            documents=[
                DocumentIngestionReport(
                    document_id=doc.id,
                    project_id=doc.project_id,
                    novel_id=doc.novel_id,
                    num_chunks=1,
                    num_embedded=1,
                    num_from_cache=0,
                    num_skipped_duplicate=0,
                    errors=[],
                )
                for doc in documents
            ],
            success=True,
            error=None,
        )

    async def fake_map_import_to_graphs(self, *, import_id, project_id):
        return {
            "project_id": project_id,
            "import_id": import_id,
            "relations_written": 0,
            "plot_nodes_written": 0,
            "plot_edges_written": 0,
            "storylines_written": 0,
        }

    monkeypatch.setattr("app.services.extraction_orchestrator_service.ExtractionOrchestratorService.build_plan", fake_build_plan)
    monkeypatch.setattr("app.services.extraction_orchestrator_service.ExtractionOrchestratorService.execute_plan", fake_execute_plan)
    monkeypatch.setattr("app.services.novel_import_service.run_ingest_pipeline", fake_run_ingest_pipeline)
    monkeypatch.setattr("app.services.mapping_engine.MappingEngine.map_import_to_graphs", fake_map_import_to_graphs)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        upload = await client.post(
            "/api/import/upload",
            files={"file": ("novel.txt", "第一章 风起\n她站在桥上。".encode("utf-8"), "text/plain")},
            data={
                "auto_extract": "false",
                "extraction_options": json.dumps(ExtractionOptions().model_dump()),
            },
        )
        assert upload.status_code == 201, upload.text
        upload_body = upload.json()
        assert upload_body["extraction_status"] == "pending"

        trigger = await client.post(
            f"/api/import/extract/{upload_body['id']}",
            json=ExtractionOptions().model_dump(),
        )
        assert trigger.status_code == 200, trigger.text
        trigger_body = trigger.json()
        assert trigger_body["extraction_status"] == "completed"
        assert trigger_body["extraction_result"]["novel_decomp"]["invariant_id"] == "NS-DATA-INGEST-INVARIANT-001"
        assert (
            trigger_body["extraction_result"]["novel_decomp"]["canonical_ingest_path"]
            == "backend/app/services/rag/ingest_pipeline.py::run_ingest_pipeline"
        )

        fetched = await client.get(f"/api/import/extractions/{upload_body['id']}")
        assert fetched.status_code == 200, fetched.text
        fetched_body = fetched.json()

    novel_decomp = fetched_body["extraction_result"]["novel_decomp"]
    assert fetched_body["extraction_status"] == "completed"
    assert novel_decomp["status"] == "completed"
    assert novel_decomp["invariant_id"] == "NS-DATA-INGEST-INVARIANT-001"
    assert novel_decomp["canonical_ingest_path"] == "backend/app/services/rag/ingest_pipeline.py::run_ingest_pipeline"
    assert novel_decomp["documents_prepared"] > 0
    assert novel_decomp["ingest_report"]["total_documents"] > 0
