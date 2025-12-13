import importlib.util
import os
import sys
import types
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Iterable

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

# 使用內存 SQLite 避免測試時依賴外部資料庫
os.environ.setdefault("DB_PROVIDER", "sqlite")
os.environ.setdefault("DATABASE_URL", "sqlite+aiosqlite:///:memory:")

from app.core.dependencies import get_current_user
from app.schemas.character import CharacterProfile
from app.schemas.user import UserInDB
from app.services.character_service import CharacterService, get_character_service


def _load_character_router():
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
        "app.api.routers.characters",
        base_dir / "api" / "routers" / "characters.py",
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules["app.api.routers.characters"] = module
    if spec.loader is None:
        raise RuntimeError("Failed to load characters router")
    spec.loader.exec_module(module)
    return module.router


app = FastAPI()
app.include_router(_load_character_router())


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


@pytest.fixture(autouse=True)
def reset_character_store():
    service = get_character_service()
    service._store.clear()
    yield
    service._store.clear()


@pytest.fixture
def client():
    original_lifespan = app.router.lifespan_context
    app.router.lifespan_context = _noop_lifespan
    app.dependency_overrides[get_current_user] = override_get_current_user
    with TestClient(app) as client:
        yield client
    app.dependency_overrides.pop(get_current_user, None)
    app.router.lifespan_context = original_lifespan


def _create_profile(
    *,
    service: CharacterService,
    profile_id: str,
    name: str,
    psychology_traits: Iterable[str],
    voice_style: Iterable[str],
    tags: Iterable[str],
) -> CharacterProfile:
    profile = CharacterProfile(
        id=profile_id,
        identity_core={"name": name, "role": "探員"},
        psychology={"traits": list(psychology_traits)},
        voice={"style": list(voice_style)},
        tags=list(tags),
    )
    return service.create_profile(profile)


def test_get_character_context_success(client):
    service = get_character_service()
    profile = _create_profile(
        service=service,
        profile_id="ctx-1",
        name="林一凡",
        psychology_traits=["brave", "curious"],
        voice_style=["calm", "analytical"],
        tags=["investigator", "ally"],
    )

    response = client.get(f"/api/characters/{profile.id}/context")
    assert response.status_code == 200

    data = response.json()
    assert data["character_id"] == profile.id
    assert "角色名稱" in data["context_text"]
    assert "林一凡" in data["context_text"]
    assert "ally" in data["context_text"] or ("tags" in data.get("sections", {}) and "ally" in data["sections"]["tags"])


def test_get_character_context_not_found(client):
    response = client.get("/api/characters/non-existent-id/context")
    assert response.status_code == 404
    assert response.json()["detail"] == "Character not found"
