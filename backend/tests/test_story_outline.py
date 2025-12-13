from __future__ import annotations

import asyncio

from httpx import AsyncClient


def test_story_outline_returns_mock_outline(api_test_app):
    app = api_test_app["app"]
    payload = {
        "idea": "A reluctant hero must choose between family and destiny.",
        "project_id": "proj-qa",
        "target_lang": "en",
    }

    async def _run():
        async with AsyncClient(app=app, base_url="http://testserver") as client:
            return await client.post("/api/story/outline", json=payload)

    response = asyncio.run(_run())
    assert response.status_code == 200
    body = response.json()

    assert body["outline"]
    assert body["outline"][0]["title"] == "Opening"
    assert body["meta"]["llm_fallback"] is False
    assert body.get("generation_settings") is not None
