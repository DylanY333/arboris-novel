import importlib.util
import os
import sys
import types
from contextlib import asynccontextmanager
from datetime import datetime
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
        identity_core={"name": name},
        psychology={"traits": list(psychology_traits)},
        voice={"style": list(voice_style)},
        tags=list(tags),
    )
    return service.create_profile(profile)


def test_patch_nonexistent_character_returns_404(client):
    payload = {"identity_core": {"name": "Ghost"}}
    response = client.patch("/api/characters/ghost/patch", json=payload)
    assert response.status_code == 404


def test_patch_character_updates_fields(client):
    service = get_character_service()
    profile = _create_profile(
        service=service,
        profile_id="char-1",
        name="Old Name",
        psychology_traits=["brave"],
        voice_style=["calm"],
        tags=["ally"],
    )
    original_updated_at = profile.updated_at

    payload = {"identity_core": {"name": "New Name"}, "tags": ["hero", "leader"]}
    response = client.patch("/api/characters/char-1/patch", json=payload)
    assert response.status_code == 200

    data = response.json()
    assert data["identity_core"]["name"] == "New Name"
    assert data["tags"] == ["hero", "leader"]
    assert data["psychology"] == {"traits": ["brave"]}
    assert datetime.fromisoformat(data["updated_at"]) > original_updated_at


def test_empty_patch_does_not_change_fields(client):
    service = get_character_service()
    profile = _create_profile(
        service=service,
        profile_id="char-2",
        name="Static",
        psychology_traits=["calm"],
        voice_style=["direct"],
        tags=["observer"],
    )
    original_snapshot = profile.model_dump()

    response = client.patch("/api/characters/char-2/patch", json={})
    assert response.status_code == 200

    data = response.json()
    assert data["identity_core"] == original_snapshot["identity_core"]
    assert data["psychology"] == original_snapshot["psychology"]
    assert data["voice"] == original_snapshot["voice"]
    assert data["tags"] == original_snapshot["tags"]
    assert datetime.fromisoformat(data["updated_at"]) >= original_snapshot["updated_at"]
