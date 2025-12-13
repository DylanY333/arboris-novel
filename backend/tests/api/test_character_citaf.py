import importlib.util
import os
import sys
import types
from contextlib import asynccontextmanager
from pathlib import Path

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

# 使用內存 SQLite 避免測試時依賴外部資料庫
os.environ.setdefault("DB_PROVIDER", "sqlite")
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

from app.core.dependencies import get_current_user
from app.schemas.user import UserInDB


def _load_character_citaf_router():
    base_dir = Path(__file__).resolve().parents[2] / "app"

    # 建立乾淨的 routers package，以避開其他缺失模組帶來的匯入問題
    api_pkg = sys.modules.get("app.api")
    if api_pkg is None:
        api_pkg = types.ModuleType("app.api")
        api_pkg.__path__ = [str(base_dir / "api")]
        sys.modules["app.api"] = api_pkg

    routers_pkg = types.ModuleType("app.api.routers")
    routers_pkg.__path__ = [str(base_dir / "api" / "routers")]
    sys.modules["app.api.routers"] = routers_pkg

    spec = importlib.util.spec_from_file_location(
        "app.api.routers.character_citaf",
        base_dir / "api" / "routers" / "character_citaf.py",
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules["app.api.routers.character_citaf"] = module
    if spec.loader is None:
        raise RuntimeError("Failed to load character_citaf router")
    spec.loader.exec_module(module)
    return module.router


app = FastAPI()
app.include_router(_load_character_citaf_router())


def override_get_current_user() -> UserInDB:
    return UserInDB(
        id=1,
        username="test-user",
        email="test@example.com",
        is_admin=False,
        must_change_password=False,
        hashed_password="hashed",
    )


@asynccontextmanager
async def _noop_lifespan(_: object):
    yield


@pytest.fixture
def client():
    original_lifespan = app.router.lifespan_context
    app.router.lifespan_context = _noop_lifespan
    app.dependency_overrides[get_current_user] = override_get_current_user
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.pop(get_current_user, None)
    app.router.lifespan_context = original_lifespan


def test_analyze_character_basic(client):
    payload = {
        "character_name": "李然",
        "raw_text": "她總是說自己不怕，但提到裁員就會失眠。她最大的夢想是有一天能開一家小書店。表面上裝作樂觀，其實內心一直在掙扎。",
    }
    response = client.post("/api/characters/analyze", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["citaf"]["fears"]
    assert data["citaf"]["aspirations"]
    assert data["citaf"]["contradictions"]
    assert data["patch"]["identity_core"]["name"] == "李然"


def test_analyze_character_without_name(client):
    payload = {
        "raw_text": "他看起來很平靜，但其實對未知未來感到害怕。",
    }
    response = client.post("/api/characters/analyze", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["citaf"]["fears"]
    # 缺少 name 亦不應造成錯誤，身份資訊可為空
    assert data["patch"]["identity_core"] is None
