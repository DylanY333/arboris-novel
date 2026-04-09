import asyncio

import pytest

from app.services.novel_import_service import NovelImportService


class _StubRecord:
    def __init__(self, project_id="p1", user_id=1):
        self.id = 1
        self.project_id = project_id
        self.user_id = user_id
        self.extraction_status = "pending"
        self.original_content = "內容"
        self.extraction_result = {"relationships": [], "plot_points": []}
        self.progress_percent = 0
        self.current_chunk = 0
        self.total_chunks = 0


class _StubRepo:
    def __init__(self, record):
        self.record = record
        self.updated = {}

    async def get_novel_import(self, import_id: int):
        return self.record

    async def update_novel_import(self, record, **data):
        self.updated.update(data)
        for k, v in data.items():
            setattr(record, k, v)
        return record

    async def create_novel_import(self, **data):
        return self.record


class _StubMappingEngine:
    def __init__(self):
        self.called = False
        self.args = None

    async def map_import_to_graphs(self, import_id: int, project_id: str):
        self.called = True
        self.args = {"import_id": import_id, "project_id": project_id}
        return {"ok": True}


class _StubOrchestrator:
    def __init__(self, result):
        self.result = result
        self.chunks = ["c1"]

    async def build_plan(self, content, options):
        class Plan:
            def __init__(self, chunks):
                self.chunks = chunks
                self.tasks = []
                self.total_chunks = len(chunks)
                self.cached_chunks = 0

        return Plan(self.chunks)

    async def execute_plan(self, plan, text, user_id, project_id, chapter_id, progress_callback, dimension_callback=None):
        progress_callback.update(chunk_index=1, total=1)
        return self.result


class _DummySession:
    async def commit(self):
        return None

    async def rollback(self):
        return None

    async def refresh(self, record):
        return None


@pytest.mark.asyncio
async def test_import_service_calls_mapping_engine_after_completion(monkeypatch):
    record = _StubRecord()
    repo = _StubRepo(record)
    mapping_engine = _StubMappingEngine()
    orchestrator = _StubOrchestrator({"relationships": [], "plot_points": []})

    service = NovelImportService(session=None)
    service.session = _DummySession()
    service.repo = repo
    service.mapping_engine = mapping_engine
    service.orchestrator = orchestrator
    service.extraction_service = orchestrator  # not used directly
    async def fake_novel_decomp_runtime_chain(*, record):
        return {
            "status": "completed",
            "invariant_id": "NS-DATA-INGEST-INVARIANT-001",
            "canonical_ingest_path": "backend/app/services/rag/ingest_pipeline.py::run_ingest_pipeline",
            "documents_prepared": 1,
            "ingest_report": {"total_documents": 1, "total_chunks": 1, "success": True},
        }
    service._run_novel_decomp_runtime_chain = fake_novel_decomp_runtime_chain

    # patch locks/progress reporter for simplicity
    from app.services import novel_import_service as module
    module._ImportProgressReporter = lambda *args, **kwargs: _DummyProgressReporter()

    await service._perform_extraction(import_id=1, user_id=1, options=None)

    assert mapping_engine.called is True
    assert mapping_engine.args == {"import_id": 1, "project_id": "p1"}
    assert "mapping" in record.extraction_result
    assert "novel_decomp" in record.extraction_result


class _DummyProgressReporter:
    def update(self, chunk_index: int, total: int):
        self.chunk_index = chunk_index
        self.total = total

    def snapshot(self):
        return (self.total, self.chunk_index, 100)

    def chunk_stats(self):
        return (self.chunk_index, 0)
