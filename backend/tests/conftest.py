from __future__ import annotations

import asyncio
import json
import os
import sys
import warnings
from pathlib import Path
from typing import Callable, List, Sequence

import pytest
from fastapi import FastAPI
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# 基礎環境隔離：強制使用 SQLite 以避免測試依賴外部 MySQL
os.environ.setdefault("SECRET_KEY", "test-secret-key")
os.environ.setdefault("MYSQL_PASSWORD", "placeholder")
os.environ.setdefault("DB_PROVIDER", "sqlite")
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
os.environ.setdefault("VECTOR_DB_URL", "")


@pytest.fixture(scope="session")
def anyio_backend():
    # Keep async backend explicit and stable across environments.
    return "asyncio"

ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.append(str(BACKEND_DIR))

from app.db.base import Base
from app import models  # noqa: F401  # 保证所有 ORM 模型在建立資料庫前註冊
from app.core.dependencies import get_current_user
from app.db.session import get_session
from app.schemas.rag_unified import RAGSearchResponseUnified
from app.schemas.user import UserInDB
from app.services.rag.embedding_service import EmbeddingBatchResult
from app.services.rag.ingest_pipeline import IngestPipeline
from app.services.rag import ingest_pipeline as ingest_pipeline_module
from app.services.rag.vector_store_service import VectorStoreService as RagVectorStoreService
from app.services.rag_engine_service import RagEngineService
from app.services.story_engine_service import StoryEngineService
from app.services.vector_store_service import VectorStoreService


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


async def _create_schema(engine):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@pytest.fixture(scope="session")
def async_engine(event_loop):
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", future=True)
    try:
        event_loop.run_until_complete(_create_schema(engine))
    except ValueError as exc:
        # NS-QA-001: fall back when greenlet is unavailable in minimal test envs
        warnings.warn(f"Skipping ORM schema setup due to missing greenlet support: {exc}")
    yield engine
    try:
        event_loop.run_until_complete(engine.dispose())
    except ValueError as exc:
        warnings.warn(f"Skipping engine dispose due to missing greenlet support: {exc}")


@pytest.fixture()
def db_session(async_engine, event_loop):
    async_session = async_sessionmaker(async_engine, expire_on_commit=False, class_=AsyncSession)
    session = async_session()
    try:
        yield session
    finally:
        event_loop.run_until_complete(session.rollback())
        event_loop.run_until_complete(session.close())


@pytest.fixture
def local_model_config(tmp_path):
    """提供本地模型測試時使用的預設環境變數與路徑。"""
    models_dir = tmp_path / "models"
    rerank_dir = tmp_path / "rerank"
    models_dir.mkdir()
    rerank_dir.mkdir()
    # 建立假檔案以符合存在性檢查
    (models_dir / "bge-small-zh-v1.5").touch()
    (rerank_dir / "bge-reranker-base").touch()

    config = {
        "EMBEDDING_PROVIDER": "bge_local",
        "LOCAL_EMBEDDING_MODEL": str(models_dir / "bge-small-zh-v1.5"),
        "RERANK_PROVIDER": "local_bge",
        "RERANK_MODEL": str(rerank_dir / "bge-reranker-base"),
    }
    return config


@pytest.fixture
def external_model_config():
    """提供外部模型測試時使用的預設環境設定。"""
    return {
        "EMBEDDING_PROVIDER": "openai",
        "EMBEDDING_BASE_URL": "https://api.openai.com/v1",
        "EMBEDDING_API_KEY": "test-openai-key",
        "EMBEDDING_MODEL": "text-embedding-3-large",
        "RERANK_PROVIDER": "system",
    }


@pytest.fixture
def apply_model_config(monkeypatch):
    """將提供的設定字典套用到環境變數，測試結束後自動還原。"""

    def _apply(config: dict[str, str]):
        for key, value in config.items():
            monkeypatch.setenv(key, value)

    return _apply


# ---------- Shared test doubles for NS-QA-001 ----------


def _patch_apirouter_for_legacy():
    """
    FastAPI <0.115 不接受 response_model_exclude_none，這裡動態打補丁以便載入現有路由。
    # NS-QA-001
    """
    import inspect
    from fastapi import APIRouter as FastAPIRouter
    import fastapi
    import fastapi.routing as routing

    if "response_model_exclude_none" in inspect.signature(FastAPIRouter.__init__).parameters:
        return FastAPIRouter

    class CompatAPIRouter(FastAPIRouter):
        def __init__(self, *args, response_model_exclude_none=None, **kwargs):
            super().__init__(*args, **kwargs)

    routing.APIRouter = CompatAPIRouter
    fastapi.APIRouter = CompatAPIRouter
    return CompatAPIRouter


@pytest.fixture(scope="session", autouse=True)
def _ensure_fastapi_router_compat():
    """
    Apply the APIRouter patch globally so test collection (including unified schema tests)
    does not fail on legacy response_model_exclude_none usage.
    """
    return _patch_apirouter_for_legacy()

def _deterministic_vector(text: str, dim: int = 8) -> List[float]:
    base = sum(ord(ch) for ch in (text or ""))
    return [((base + i) % 17) / 17.0 for i in range(dim)]


@pytest.fixture
def mock_embedding_service():
    """Deterministic embedding backend for RAG search."""

    class _MockEmbeddingService:
        def __init__(self, dim: int = 8):
            self.dim = dim

        async def embed_text(self, text: str) -> List[float]:
            return _deterministic_vector(text, self.dim)

        async def embed_texts(self, texts: Sequence[str]) -> List[List[float]]:
            return [_deterministic_vector(t, self.dim) for t in texts]

    return _MockEmbeddingService()


@pytest.fixture
def mock_batch_embedding_service():
    """Embedding service for the ingest pipeline that returns EmbeddingBatchResult."""

    class _MockBatchEmbeddingService:
        def __init__(self, dim: int = 8):
            self.dim = dim

        async def embed_texts(self, texts: Sequence[str]) -> EmbeddingBatchResult:
            return EmbeddingBatchResult(
                embeddings=[_deterministic_vector(t, self.dim) for t in texts],
                from_cache=0,
            )

    return _MockBatchEmbeddingService()


@pytest.fixture
def fake_llm_service():
    """Mock LLM service for StoryEngine outline endpoint."""

    class _FakeLLMService:
        async def get_llm_response(self, system_prompt: str, conversation_history: list, **kwargs):
            outline = [
                {"id": "step-1", "title": "Opening", "summary": "Mocked outline start"},
                {"id": "step-2", "title": "Conflict", "summary": "Mocked outline conflict"},
            ]
            payload = json.dumps(outline)
            if kwargs.get("return_usage"):
                return payload, {"prompt_tokens": 1, "completion_tokens": 1}
            return payload

    return _FakeLLMService()


@pytest.fixture
def override_current_user() -> Callable[[], UserInDB]:
    """Bypass authentication for API tests."""

    def _override() -> UserInDB:
        return UserInDB(
            id=1,
            username="test-user",
            email="test@example.com",
            is_admin=True,
            must_change_password=False,
            hashed_password="hashed",
        )

    return _override


@pytest.fixture
def rag_vector_store(tmp_path_factory) -> VectorStoreService:
    """Isolated SQLite vector store for RAG API tests."""
    db_path = tmp_path_factory.mktemp("rag_vectors") / "rag_vectors.db"
    store = VectorStoreService(db_path=str(db_path))
    asyncio.run(store.ensure_rag_schema())
    return store


@pytest.fixture
def api_test_app(
    mock_embedding_service,
    mock_batch_embedding_service,
    fake_llm_service,
    override_current_user,
    rag_vector_store,
):
    """
    Lightweight FastAPI app with RAG + StoryEngine routers wired to test doubles.
    Keeps production code untouched while providing deterministic behavior.
    """

    async def override_get_session():
        yield None

    _patch_apirouter_for_legacy()
    from app.api.routers import rag_engine as rag_router
    from app.api.routers import story_engine as story_router

    rag_service = RagEngineService(
        session=None,
        embedding_service=mock_embedding_service,
        vector_store=rag_vector_store,
    )
    # Ensure router-level shared store points to the test instance
    original_store = rag_router._shared_vector_store
    rag_router._shared_vector_store = rag_vector_store

    # Wire ingest pipeline to deterministic embedding + test store
    original_pipeline = ingest_pipeline_module._shared_pipeline
    ingest_pipeline_module._shared_pipeline = IngestPipeline(
        embedding_service=mock_batch_embedding_service,
        vector_store=RagVectorStoreService(backend=rag_vector_store),
        chunk_size=256,
        chunk_overlap=0,
    )

    # StoryEngine with mocked LLM + empty RAG search
    class _DummyRagEngine:
        async def search(self, payload):
            return RAGSearchResponseUnified(
                hits=[],
                page=1,
                page_size=getattr(payload, "top_k", 5),
                total=0,
                has_more=False,
                query=getattr(payload, "query", None),
                debug={"backend": "sqlite", "hit_count": 0},
            )

    story_service = StoryEngineService(None)
    story_service.llm_service = fake_llm_service  # NS-QA-001: mock LLM
    original_story_rag_engine = story_service.story_rag_service.rag_engine
    original_auto_rag_engine = story_service.auto_rag_service.orchestrator.rag_engine
    story_service.story_rag_service.rag_engine = _DummyRagEngine()
    story_service.auto_rag_service.orchestrator.rag_engine = _DummyRagEngine()

    app = FastAPI()
    app.include_router(rag_router.router)
    app.include_router(story_router.router)

    app.dependency_overrides[get_current_user] = override_current_user
    app.dependency_overrides[get_session] = override_get_session
    app.dependency_overrides[rag_router.get_service] = lambda: rag_service
    app.dependency_overrides[story_router.get_service] = lambda: story_service

    try:
        yield {
            "app": app,
            "vector_store": rag_vector_store,
            "restore": {
                "store": original_store,
                "pipeline": original_pipeline,
                "story_rag_engine": original_story_rag_engine,
                "auto_rag_engine": original_auto_rag_engine,
            },
        }
    finally:
        app.dependency_overrides.clear()
        rag_router._shared_vector_store = original_store
        ingest_pipeline_module._shared_pipeline = original_pipeline
        story_service.story_rag_service.rag_engine = original_story_rag_engine
        story_service.auto_rag_service.orchestrator.rag_engine = original_auto_rag_engine
