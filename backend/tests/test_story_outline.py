from __future__ import annotations

from httpx import ASGITransport, AsyncClient


def test_story_outline_returns_mock_outline(event_loop, api_test_app):
    app = api_test_app["app"]
    payload = {
        "idea": "A reluctant hero must choose between family and destiny.",
        "project_id": "proj-qa",
        "target_lang": "en",
    }

    async def _run():
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://testserver") as client:
            return await client.post("/api/story/outline", json=payload)

    response = event_loop.run_until_complete(_run())
    assert response.status_code == 200
    body = response.json()

    assert body["outline"]
    assert body["outline"][0]["title"] == "Opening"
    assert body["meta"]["llm_fallback"] is False
    assert body.get("generation_settings") is not None
