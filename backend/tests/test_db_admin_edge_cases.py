import asyncio

import pytest

from app.db import init_db
from test_db_init_mysql import _prepare_mysql_settings


class _DummyAdminConnection:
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


class _DummyAdminEngine:
    def __init__(self, exc: Exception | None = None):
        self.exc = exc
        self.disposed = False
        self.begin_called = 0

    def begin(self):
        self.begin_called += 1
        return _DummyAdminConnection(self.exc)

    async def dispose(self):
        self.disposed = True


def test_admin_auth_failure_fail_fast(monkeypatch):
    _prepare_mysql_settings(
        monkeypatch,
        {
            "MYSQL_ADMIN_USER": "admin_user",
            "MYSQL_ADMIN_PASSWORD": "WrongPassword",
        },
    )

    verify_calls = []

    async def fake_verify(url, user_label):
        verify_calls.append(user_label)
        raise init_db.DatabaseMissingError()

    dummy_engine = _DummyAdminEngine(init_db.MySQLOperationalError(1045, "Access denied"))

    monkeypatch.setattr(init_db, "_verify_mysql_connection", fake_verify)
    monkeypatch.setattr(init_db, "create_async_engine", lambda *_args, **_kwargs: dummy_engine)

    with pytest.raises(RuntimeError) as excinfo:
        asyncio.run(init_db._ensure_database_exists())

    message = str(excinfo.value)
    assert "管理员" in message or "admin" in message
    assert "认证" in message or "Access denied" in message or "密码" in message
    assert dummy_engine.begin_called == 1
    assert len(verify_calls) == 1
    assert dummy_engine.disposed is True


def test_admin_missing_privilege_fails_fast(monkeypatch):
    _prepare_mysql_settings(
        monkeypatch,
        {
            "MYSQL_ADMIN_USER": "admin_user",
            "MYSQL_ADMIN_PASSWORD": "HasNoPrivilege",
        },
    )

    verify_calls = []

    async def fake_verify(url, user_label):
        verify_calls.append(user_label)
        raise init_db.DatabaseMissingError()

    dummy_engine = _DummyAdminEngine(
        init_db.MySQLOperationalError(
            1044,
            "Access denied; you need (at least one of) the SUPER privilege(s) for this operation",
        )
    )

    monkeypatch.setattr(init_db, "_verify_mysql_connection", fake_verify)
    monkeypatch.setattr(init_db, "create_async_engine", lambda *_args, **_kwargs: dummy_engine)

    with pytest.raises(init_db.MySQLOperationalError) as excinfo:
        asyncio.run(init_db._ensure_database_exists())

    message = str(excinfo.value)
    assert "Access denied" in message or "权限" in message or "privilege" in message
    assert dummy_engine.begin_called == 1
    assert len(verify_calls) == 1
    assert dummy_engine.disposed is True
