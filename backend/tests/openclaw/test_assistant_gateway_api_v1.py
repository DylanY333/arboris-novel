from __future__ import annotations

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.routers.openclaw_assistant import router
from app.core.dependencies import get_current_user
from app.schemas.user import UserInDB


def _override_current_user() -> UserInDB:
    return UserInDB(
        id=1,
        username="personal-user",
        email="personal@example.com",
        is_admin=True,
        must_change_password=False,
        hashed_password="x",
    )


def _make_client() -> TestClient:
    app = FastAPI()
    app.include_router(router)
    app.dependency_overrides[get_current_user] = _override_current_user
    return TestClient(app)


def test_assistant_gateway_response_contains_governed_fields(monkeypatch):
    from app.services import openclaw_assistant_service as svc

    def _fake_blocks(*, payload_v3: dict) -> dict:
        _ = payload_v3
        return {
            "ok": True,
            "blocks": [
                {
                    "block_type": "system",
                    "content": "stable-system-block",
                    "source": "hot_core",
                    "sha256": "0" * 64,
                }
            ],
            "meta": {},
        }

    monkeypatch.setattr(svc, "build_prompt_blocks", _fake_blocks)

    payload = {
        "project_id": "novel-system",
        "novel_id": "n-1",
        "chapter_id": "c-1",
        "scene_id": "s-1",
        "intent": "prompt_review",
        "payload_v3_ref": {"scene_type": "scene"},
        "constraints": {"tone": "tense"},
        "safety_mode": "snapshot_only",
    }

    with _make_client() as client:
        resp = client.post("/api/openclaw/assistant", json=payload)

    assert resp.status_code == 200, resp.text
    body = resp.json()
    assert body["intent_label_zh"] == "提示詞審查"
    assert isinstance(body.get("risk_flags"), list)
    assert "prompt_review_requires_reviewer_verdict" in body["risk_flags"]
    assert body["mutation_plan_ref"]["writeback"] == "none"
    assert body["rollbackability"]["status"] == "不適用"
    assert body["evidence_ref"].get("evidence_id")
    assert len(body["evidence_ref"].get("request_sha256", "")) == 64


def test_assistant_gateway_schema_validation_deterministic_error():
    payload = {
        "intent": "draft",
        "payload_v3_ref": {},
        "constraints": {},
        "safety_mode": "snapshot_only",
    }

    with _make_client() as client:
        resp = client.post("/api/openclaw/assistant", json=payload)

    assert resp.status_code == 422
    detail = resp.json().get("detail", [])
    assert any((row.get("loc") or [None])[-1] == "project_id" for row in detail)
