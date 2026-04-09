from __future__ import annotations

import importlib.util
import sys
import types
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.core.dependencies import get_current_user
from app.schemas.user import UserInDB


def _load_dbqa_router():
    base_dir = Path(__file__).resolve().parents[2] / "app"
    api_pkg = sys.modules.get("app.api")
    if api_pkg is None:
        api_pkg = types.ModuleType("app.api")
        api_pkg.__path__ = [str(base_dir / "api")]
        sys.modules["app.api"] = api_pkg

    routers_pkg = types.ModuleType("app.api.routers")
    routers_pkg.__path__ = [str(base_dir / "api" / "routers")]
    sys.modules["app.api.routers"] = routers_pkg

    spec = importlib.util.spec_from_file_location(
        "app.api.routers.dbqa",
        base_dir / "api" / "routers" / "dbqa.py",
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules["app.api.routers.dbqa"] = module
    if spec.loader is None:
        raise RuntimeError("Failed to load dbqa router")
    spec.loader.exec_module(module)
    return module


def _default_user() -> UserInDB:
    return UserInDB(
        id=1,
        username="dbqa-user",
        email="dbqa@example.com",
        is_admin=True,
        must_change_password=False,
        hashed_password="hashed",
    )


def test_dbqa_health_matrix_route():
    module = _load_dbqa_router()

    class FakeService:
        async def get_health_matrix(self):
            return {
                "active_provider": "sqlite",
                "enabled_providers": ["sqlite"],
                "providers": [
                    {
                        "provider": "sqlite",
                        "connectivity_status": "OK",
                        "schema_status": "OK",
                        "migration_status": "WARN",
                        "config_status": "WARN",
                        "overall_health": "WARN",
                        "details": {"connectivity": {"message": "Connected successfully"}},
                    }
                ],
            }

    app = FastAPI()
    app.include_router(module.router)
    app.dependency_overrides[get_current_user] = _default_user
    app.dependency_overrides[module.get_service] = lambda: FakeService()

    with TestClient(app) as client:
        response = client.get("/api/dbqa/health-matrix")

    assert response.status_code == 200
    payload = response.json()
    assert payload["active_provider"] == "sqlite"
    assert payload["providers"][0]["provider"] == "sqlite"
    assert payload["providers"][0]["overall_health"] == "WARN"

def test_dbqa_provider_health_route():
    module = _load_dbqa_router()

    class FakeService:
        async def get_health_matrix(self):
            return {
                "active_provider": "sqlite",
                "enabled_providers": ["sqlite"],
                "providers": [],
            }

        async def get_provider_health(self, provider: str):
            if provider != "sqlite":
                raise KeyError(provider)
            return {
                "provider": "sqlite",
                "connectivity_status": "OK",
                "schema_status": "OK",
                "migration_status": "WARN",
                "config_status": "WARN",
                "overall_health": "WARN",
                "details": {"connectivity": {"message": "Connected successfully"}},
            }

    app = FastAPI()
    app.include_router(module.router)
    app.dependency_overrides[get_current_user] = _default_user
    app.dependency_overrides[module.get_service] = lambda: FakeService()

    with TestClient(app) as client:
        ok = client.get("/api/dbqa/health-matrix/sqlite")
        miss = client.get("/api/dbqa/health-matrix/postgres")

    assert ok.status_code == 200
    assert ok.json()["provider"] == "sqlite"
    assert miss.status_code == 404
