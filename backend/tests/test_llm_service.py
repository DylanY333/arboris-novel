from __future__ import annotations

import pytest
from fastapi import HTTPException

from app.services.llm_service import LLMService
from app.models import LLMConfig
from app.core.config import settings


class _DummySuccessResponse:
    def __init__(self, content: str = "OK"):
        self.choices = [
            type("Choice", (), {"message": type("Message", (), {"content": content})()})()
        ]


class _DummySuccessCompletions:
    async def create(self, **kwargs):
        return _DummySuccessResponse()


class _DummyFailCompletions:
    async def create(self, **kwargs):
        raise RuntimeError("connection error")


class _DummyChat:
    def __init__(self, completions):
        self.completions = completions


class _DummyEmbeddingResponse:
    def __init__(self, embedding: list[float] | tuple[float, ...]):
        self.data = [type("Item", (), {"embedding": list(embedding)})()]


class _DummyEmbeddings:
    def __init__(self, embedding: list[float] | tuple[float, ...] = (0.1, 0.2)):
        self._embedding = list(embedding)

    async def create(self, **kwargs):
        return _DummyEmbeddingResponse(self._embedding)


class _DummyFailEmbeddings:
    async def create(self, **kwargs):
        raise RuntimeError("embedding error")


class _DummyAsyncOpenAI:
    def __init__(
        self,
        completions=None,
        embeddings=None,
        *,
        api_key: str,
        base_url: str | None = None,
        timeout: int | None = None,
    ):
        self.api_key = api_key
        self.base_url = base_url
        self.timeout = timeout
        self.chat = _DummyChat(completions or _DummySuccessCompletions())
        self.embeddings = embeddings or _DummyEmbeddings()


class _DummyOllamaClient:
    def __init__(self, host: str):
        self.host = host

    async def embeddings(self, *, model: str, prompt: str):
        return {"embedding": [0.1, 0.2, 0.3]}


@pytest.mark.asyncio
async def test_test_llm_connection_success(monkeypatch, db_session):
    monkeypatch.setattr(
        "app.services.llm_service.AsyncOpenAI",
        lambda api_key, base_url=None: _DummyAsyncOpenAI(_DummySuccessCompletions(), api_key=api_key, base_url=base_url),
    )
    service = LLMService(db_session)

    result = await service.test_llm_connection(
        None,
        override={"api_key": "dummy-key", "model": "gpt-test"},
    )

    assert result["status"] == "ok"
    assert result["model"] == "gpt-test"
    assert result["preview"] == "OK"


@pytest.mark.asyncio
async def test_test_llm_connection_failure(monkeypatch, db_session):
    monkeypatch.setattr(
        "app.services.llm_service.AsyncOpenAI",
        lambda api_key, base_url=None: _DummyAsyncOpenAI(_DummyFailCompletions(), api_key=api_key, base_url=base_url),
    )
    service = LLMService(db_session)

    with pytest.raises(HTTPException) as excinfo:
        await service.test_llm_connection(
            None,
            override={"api_key": "dummy-key", "model": "gpt-test"},
        )

    assert excinfo.value.status_code == 400
    assert "無法連線" in excinfo.value.detail


@pytest.mark.asyncio
async def test_test_llm_connection_missing_api_key(monkeypatch, db_session):
    service = LLMService(db_session)

    async def _resolver(_user_id, override=None, flow=None):
        return {"api_key": None, "base_url": None, "model": None}

    monkeypatch.setattr(service, "_resolve_llm_config", _resolver)

    with pytest.raises(HTTPException) as excinfo:
        await service.test_llm_connection(None)

    assert excinfo.value.status_code == 400
    assert "API Key" in excinfo.value.detail


@pytest.mark.asyncio
async def test_test_embedding_connection_success_remote(monkeypatch, db_session):
    async def _resolve_embedding(_user_id, override=None):
        return {
            "provider": "openai",
            "base_url": "https://api.example.com/v1",
            "api_key": "dummy-key",
            "model": "text-embedding-3-small",
        }

    service = LLMService(db_session)
    monkeypatch.setattr(service, "_resolve_embedding_config", _resolve_embedding, raising=False)
    monkeypatch.setattr(
        "app.services.llm_service.AsyncOpenAI",
        lambda api_key, base_url=None, timeout=None: _DummyAsyncOpenAI(
            embeddings=_DummyEmbeddings([0.1, 0.2, 0.3]),
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
        ),
    )

    result = await service.test_embedding_connection(None)

    assert result["status"] == "ok"
    assert result["provider"] == "openai"
    assert result["dimension"] == 3


@pytest.mark.asyncio
async def test_test_embedding_connection_failure_remote(monkeypatch, db_session):
    async def _resolve_embedding(_user_id, override=None):
        return {
            "provider": "openai",
            "base_url": "https://api.example.com/v1",
            "api_key": "dummy-key",
            "model": "text-embedding-3-small",
        }

    service = LLMService(db_session)
    monkeypatch.setattr(service, "_resolve_embedding_config", _resolve_embedding, raising=False)
    monkeypatch.setattr(
        "app.services.llm_service.AsyncOpenAI",
        lambda api_key, base_url=None, timeout=None: _DummyAsyncOpenAI(
            embeddings=_DummyFailEmbeddings(),
            api_key=api_key,
            base_url=base_url,
            timeout=timeout,
        ),
    )

    with pytest.raises(HTTPException) as excinfo:
        await service.test_embedding_connection(None)

    assert excinfo.value.status_code == 400
    assert "無法連線嵌入服務" in excinfo.value.detail


@pytest.mark.asyncio
async def test_test_embedding_connection_missing_api_key(monkeypatch, db_session):
    async def _resolve_embedding(_user_id, override=None):
        return {
            "provider": "openai",
            "base_url": None,
            "api_key": None,
            "model": "text-embedding-3-small",
        }

    service = LLMService(db_session)
    monkeypatch.setattr(service, "_resolve_embedding_config", _resolve_embedding, raising=False)

    with pytest.raises(HTTPException) as excinfo:
        await service.test_embedding_connection(None)

    assert excinfo.value.status_code == 400
    assert "API Key" in excinfo.value.detail


@pytest.mark.asyncio
async def test_test_embedding_connection_success_ollama(monkeypatch, db_session):
    async def _resolve_embedding(_user_id, override=None):
        return {
            "provider": "ollama",
            "base_url": "http://127.0.0.1:11434",
            "api_key": None,
            "model": "nomic-embed-text:latest",
        }

    service = LLMService(db_session)
    monkeypatch.setattr(service, "_resolve_embedding_config", _resolve_embedding, raising=False)
    monkeypatch.setattr("app.services.llm_service.OllamaAsyncClient", lambda host: _DummyOllamaClient(host))

    result = await service.test_embedding_connection(None)

    assert result["status"] == "ok"
    assert result["provider"] == "ollama"
    assert result["dimension"] == 3


@pytest.mark.asyncio
async def test_get_embedding_local(monkeypatch, db_session):
    async def _resolve_embedding(_user_id, override=None):
        return {
            "provider": "bge_local",
            "base_url": None,
            "api_key": None,
            "model": "local-bge",
        }

    async def _fake_embed(text: str, model_name: str):
        assert model_name == "local-bge"
        return [0.1, 0.2, 0.3]

    service = LLMService(db_session)
    monkeypatch.setattr(service, "_resolve_embedding_config", _resolve_embedding, raising=False)
    monkeypatch.setattr(service, "_embed_with_local_bge", _fake_embed, raising=False)

    embedding = await service.get_embedding("測試文本", user_id=None)

    assert embedding == [0.1, 0.2, 0.3]


@pytest.mark.asyncio
async def test_get_rerank_config(monkeypatch, db_session):
    monkeypatch.setattr(settings, "rerank_provider", "local_bge", raising=False)
    monkeypatch.setattr(settings, "rerank_model", "default-reranker", raising=False)
    service = LLMService(db_session)
    config = await service.get_rerank_config(None)
    assert config["provider"] == "local_bge"
    assert config["model"] == "default-reranker"


@pytest.mark.asyncio
async def test_get_rerank_config_user_override(monkeypatch, db_session):
    monkeypatch.setattr(settings, "rerank_provider", None, raising=False)
    monkeypatch.setattr(settings, "rerank_model", "default-reranker", raising=False)
    instance = LLMConfig(
        user_id=123,
        llm_provider_url=None,
        llm_provider_api_key=None,
        llm_provider_model=None,
        embedding_provider=None,
        embedding_base_url=None,
        embedding_api_key=None,
        embedding_model=None,
        rerank_provider="local_bge",
        rerank_model="custom-reranker",
    )
    db_session.add(instance)
    await db_session.commit()

    service = LLMService(db_session)
    config = await service.get_rerank_config(123)
    assert config["provider"] == "local_bge"
    assert config["model"] == "custom-reranker"


@pytest.mark.asyncio
async def test_resolve_embedding_config_deepseek_trim(monkeypatch, db_session):
    service = LLMService(db_session)

    class DummyConfig:
        embedding_provider = 'deepseek'
        embedding_base_url = 'https://api.deepseek.com/v1'
        embedding_api_key = 'dummy'
        embedding_model = 'deepseek-embedding'

    async def fake_get_by_user(user_id):
        return DummyConfig()

    async def fake_get_config_value(key):
        return None

    monkeypatch.setattr(service.llm_repo, 'get_by_user', fake_get_by_user)
    monkeypatch.setattr(service, '_get_config_value', fake_get_config_value)

    result = await service._resolve_embedding_config(user_id=1)

    assert result['provider'] == 'deepseek'
    assert result['base_url'] == 'https://api.deepseek.com'
    assert result['model'] == 'deepseek-embedding'


@pytest.mark.asyncio
async def test_resolve_embedding_config_siliconflow_trim(monkeypatch, db_session):
    service = LLMService(db_session)

    class DummyConfig:
        embedding_provider = 'siliconflow'
        embedding_base_url = 'https://api.siliconflow.cn/v1/embeddings'
        embedding_api_key = 'dummy'
        embedding_model = 'BAAI/bge-m3'

    async def fake_get_by_user(user_id):
        return DummyConfig()

    async def fake_get_config_value(key):
        return None

    monkeypatch.setattr(service.llm_repo, 'get_by_user', fake_get_by_user)
    monkeypatch.setattr(service, '_get_config_value', fake_get_config_value)

    result = await service._resolve_embedding_config(user_id=1)

    assert result['provider'] == 'siliconflow'
    assert result['base_url'] == 'https://api.siliconflow.cn/v1'
    assert result['model'] == 'BAAI/bge-m3'
