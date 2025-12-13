import asyncio
from unittest.mock import AsyncMock

import pytest

from app.core import config
from app.db import init_db


def _prepare_mysql_settings(monkeypatch, extra_env: dict[str, str | None] | None = None) -> config.Settings:
    base_env = {
        "DB_PROVIDER": "mysql",
        "MYSQL_HOST": "db",
        "MYSQL_PORT": "3306",
        "MYSQL_DATABASE": "arboris",
        "MYSQL_USER": "arboris",
        "MYSQL_PASSWORD": "ChangeMe_Password123",
        "DATABASE_URL": "",
        "SECRET_KEY": "test-secret",
    }
    if extra_env:
        base_env.update(extra_env)

    for key, value in base_env.items():
        if value is None:
            monkeypatch.delenv(key, raising=False)
        else:
            monkeypatch.setenv(key, str(value))

    # Ensure admin creds are unset unless explicitly provided
    if "MYSQL_ADMIN_USER" not in base_env:
        monkeypatch.delenv("MYSQL_ADMIN_USER", raising=False)
    if "MYSQL_ADMIN_PASSWORD" not in base_env:
        monkeypatch.delenv("MYSQL_ADMIN_PASSWORD", raising=False)

    new_settings = config.Settings()
    monkeypatch.setattr(init_db, "settings", new_settings)
    return new_settings


def test_ensure_database_exists_mysql_success(monkeypatch):
    _prepare_mysql_settings(monkeypatch)

    verify_calls = []

    async def fake_verify(url, user_label):
        verify_calls.append((url, user_label))

    create_mock = AsyncMock()
    monkeypatch.setattr(init_db, "_verify_mysql_connection", fake_verify)
    monkeypatch.setattr(init_db, "_create_mysql_database_if_allowed", create_mock)

    asyncio.run(init_db._ensure_database_exists())

    assert len(verify_calls) == 1
    create_mock.assert_not_called()


def test_ensure_database_exists_mysql_auth_failure(monkeypatch):
    _prepare_mysql_settings(monkeypatch)

    async def fake_verify(url, user_label):
        init_db._raise_mysql_auth_error(user_label)

    create_mock = AsyncMock()
    monkeypatch.setattr(init_db, "_verify_mysql_connection", fake_verify)
    monkeypatch.setattr(init_db, "_create_mysql_database_if_allowed", create_mock)

    with pytest.raises(RuntimeError) as excinfo:
        asyncio.run(init_db._ensure_database_exists())

    assert "认证" in str(excinfo.value) or "認證" in str(excinfo.value) or "密码" in str(excinfo.value)
    create_mock.assert_not_called()


def test_missing_mysql_database_without_admin(monkeypatch):
    _prepare_mysql_settings(monkeypatch)

    verify_calls = {"count": 0}

    async def fake_verify(url, user_label):
        verify_calls["count"] += 1
        raise init_db.DatabaseMissingError()

    create_called = {"called": False}

    async def fake_create(url, database):
        create_called["called"] = True
        raise RuntimeError("MYSQL_ADMIN_USER/MYSQL_ADMIN_PASSWORD")

    monkeypatch.setattr(init_db, "_verify_mysql_connection", fake_verify)
    monkeypatch.setattr(init_db, "_create_mysql_database_if_allowed", fake_create)

    with pytest.raises(RuntimeError) as excinfo:
        asyncio.run(init_db._ensure_database_exists())

    assert "MYSQL_ADMIN" in str(excinfo.value) or "数据库" in str(excinfo.value)
    assert verify_calls["count"] == 1
    assert create_called["called"] is True


def test_missing_mysql_database_with_admin_creation(monkeypatch):
    _prepare_mysql_settings(
        monkeypatch,
        {
            "MYSQL_ADMIN_USER": "admin_user",
            "MYSQL_ADMIN_PASSWORD": "AdminPass123",
        },
    )

    verify_calls = []

    async def fake_verify(url, user_label):
        verify_calls.append((url, user_label))
        if len(verify_calls) == 1:
            raise init_db.DatabaseMissingError()

    create_mock = AsyncMock()
    monkeypatch.setattr(init_db, "_verify_mysql_connection", fake_verify)
    monkeypatch.setattr(init_db, "_create_mysql_database_if_allowed", create_mock)

    asyncio.run(init_db._ensure_database_exists())

    assert create_mock.await_count == 1
    assert len(verify_calls) == 2


class _DummyConnection:
    def __init__(self, exc: Exception | None = None):
        self.exc = exc

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return False

    async def execute(self, _):
        if self.exc:
            raise self.exc
        return None


class _DummyEngine:
    def __init__(self, exc: Exception | None = None):
        self.exc = exc
        self.disposed = False

    def connect(self):
        return _DummyConnection(self.exc)

    async def dispose(self):
        self.disposed = True


def test_verify_mysql_connection_translates_auth_error(monkeypatch):
    settings = _prepare_mysql_settings(monkeypatch)
    url = init_db.make_url(settings.sqlalchemy_database_uri)
    dummy_engine = _DummyEngine(init_db.MySQLOperationalError(1045, "Access denied"))

    monkeypatch.setattr(init_db, "create_async_engine", lambda *_args, **_kwargs: dummy_engine)

    with pytest.raises(RuntimeError) as excinfo:
        asyncio.run(init_db._verify_mysql_connection(url, "应用数据库用户"))

    assert "认证" in str(excinfo.value) or "認證" in str(excinfo.value)
    assert dummy_engine.disposed is True


def test_verify_mysql_connection_translates_missing_db(monkeypatch):
    settings = _prepare_mysql_settings(monkeypatch)
    url = init_db.make_url(settings.sqlalchemy_database_uri)
    dummy_engine = _DummyEngine(init_db.MySQLOperationalError(1049, "Unknown database"))

    monkeypatch.setattr(init_db, "create_async_engine", lambda *_args, **_kwargs: dummy_engine)

    with pytest.raises(init_db.DatabaseMissingError):
        asyncio.run(init_db._verify_mysql_connection(url, "应用数据库用户"))

    assert dummy_engine.disposed is True
