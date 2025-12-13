import pytest

from app.core import config


def _make_settings(monkeypatch, env: dict[str, str | None]) -> config.Settings:
    """Helper to apply env vars and create a fresh Settings instance."""
    env_with_defaults = {"SECRET_KEY": "test-secret"}
    env_with_defaults.update(env)

    for key, value in env_with_defaults.items():
        if value is None:
            monkeypatch.delenv(key, raising=False)
        else:
            monkeypatch.setenv(key, str(value))
    return config.Settings()


def test_mysql_url_composition(monkeypatch):
    settings = _make_settings(
        monkeypatch,
        {
            "DB_PROVIDER": "mysql",
            "MYSQL_HOST": "db",
            "MYSQL_PORT": "3306",
            "MYSQL_DATABASE": "arboris",
            "MYSQL_USER": "arboris",
            "MYSQL_PASSWORD": "ChangeMe_Password123",
            "DATABASE_URL": "",
        },
    )

    uri = settings.sqlalchemy_database_uri
    assert uri.startswith("mysql+asyncmy://")
    assert "arboris:ChangeMe_Password123@db:3306/arboris" in uri


def test_sqlite_url_composition(monkeypatch):
    settings = _make_settings(
        monkeypatch,
        {
            "DB_PROVIDER": "sqlite",
            "DATABASE_URL": "",
        },
    )

    uri = settings.sqlalchemy_database_uri
    assert uri.startswith("sqlite+aiosqlite://")


def test_database_url_fallback_when_provider_unknown(monkeypatch):
    settings = _make_settings(
        monkeypatch,
        {
            "DB_PROVIDER": "mysql",
            "DATABASE_URL": "mysql+asyncmy://foo:bar@db:3306/otherdb",
        },
    )
    # 模擬非 mysql/sqlite 的 provider，觸發 DATABASE_URL fallback 分支
    settings.db_provider = "unknown"

    uri = settings.sqlalchemy_database_uri
    assert "foo:bar@db:3306/otherdb" in uri


def test_mysql_missing_required_fields(monkeypatch):
    with pytest.raises((ValueError, RuntimeError)) as excinfo:
        _make_settings(
            monkeypatch,
            {
                "DB_PROVIDER": "mysql",
                "MYSQL_HOST": "db",
                "MYSQL_PORT": "3306",
                "MYSQL_DATABASE": "arboris",
                "MYSQL_USER": "",
                "MYSQL_PASSWORD": "",
                "DATABASE_URL": "",
            },
        ).sqlalchemy_database_uri

    message = str(excinfo.value)
    assert "MYSQL" in message
    assert "MYSQL_USER" in message and "MYSQL_PASSWORD" in message


def test_database_url_normalization(monkeypatch):
    settings = _make_settings(
        monkeypatch,
        {
            "DB_PROVIDER": "mysql",
            "DATABASE_URL": "mysql+asyncmy://foo:bar@db:3306/otherdb///",
        },
    )
    settings.db_provider = "other"

    uri = settings.sqlalchemy_database_uri
    assert uri == "mysql+asyncmy://foo:bar@db:3306/otherdb"
