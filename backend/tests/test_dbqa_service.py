from __future__ import annotations

import importlib
import sys

from fastapi.testclient import TestClient


def _reset_router_import(monkeypatch) -> None:
    affected = [
        name for name in sys.modules if name == "app.api.routers" or name.startswith("app.api.routers.")
    ]
    for name in affected:
        monkeypatch.delitem(sys.modules, name, raising=False)


def test_dbqa_health_matrix_is_exposed_from_main_app(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DB_PROVIDER", "sqlite")
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    monkeypatch.setenv("VECTOR_DB_URL", "")
    monkeypatch.setenv("VECTOR_DB_AUTH_TOKEN", "")

    import app.core.config as config_module

    config_module = importlib.reload(config_module)
    _reset_router_import(monkeypatch)

    import app.main as main_module

    main_module = importlib.reload(main_module)

    with TestClient(main_module.app) as client:
        response = client.get("/api/dbqa/health-matrix")

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["active_provider"] == "sqlite"
    providers = {row["provider"]: row for row in payload["providers"]}
    assert "sqlite" in providers
    assert providers["mysql"]["overall_health"] == "N/A"

def test_dbqa_provider_health_is_exposed_from_main_app(monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    monkeypatch.setenv("DB_PROVIDER", "sqlite")
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///:memory:")
    monkeypatch.setenv("VECTOR_DB_URL", "")
    monkeypatch.setenv("VECTOR_DB_AUTH_TOKEN", "")

    import app.core.config as config_module

    config_module = importlib.reload(config_module)
    _reset_router_import(monkeypatch)

    import app.main as main_module

    main_module = importlib.reload(main_module)

    with TestClient(main_module.app) as client:
        response = client.get("/api/dbqa/health-matrix/sqlite")
        missing = client.get("/api/dbqa/health-matrix/postgres")

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload["provider"] == "sqlite"
    assert missing.status_code == 404
