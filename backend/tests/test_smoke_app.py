import importlib

import pytest
from fastapi.testclient import TestClient


def test_app_health_smoke_with_sqlite(monkeypatch):
    """
    NS-QA-DB-001: smoke test for config+init integration.
    Ensures the FastAPI app can boot in SQLite mode and respond to /api/health.
    """
    monkeypatch.setenv("DB_PROVIDER", "sqlite")
    monkeypatch.setenv("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

    import app.core.config as config_module
    import app.main as main_module

    config_module = importlib.reload(config_module)
    main_module = importlib.reload(main_module)

    assert config_module.settings.is_sqlite_backend, "Smoke test must run with SQLite backend"

    try:
        with TestClient(main_module.app) as client:
            response = client.get("/api/health")
    except Exception as exc:  # pragma: no cover - explicit failure path for NS-QA pipeline visibility
        pytest.fail(f"App failed to start with SQLite provider: {exc}")

    assert response.status_code == 200, response.text
    payload = response.json()
    assert payload.get("status") == "healthy"
    assert payload.get("app") == config_module.settings.app_name
    assert payload.get("version") == main_module.app.version
