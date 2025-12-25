from __future__ import annotations

from app.services.writingdesk.minimal_view_v1 import render_minimal_view


def test_happy_path_same_input_deep_equal() -> None:
    snapshot = {
        "snapshot_id": "sid",
        "snapshot_sha256": "sha",
        "generation_result": {"text": "hello"},
        "evaluation_preview": {"score": 1},
    }

    v1 = render_minimal_view(snapshot=snapshot)
    v2 = render_minimal_view(snapshot=snapshot)

    assert v1 == v2
    assert v1["ok"] is True
    assert set(v1.keys()) == {"ok", "header", "sections"}
    assert v1["header"]["snapshot_id"] == "sid"
    assert v1["header"]["snapshot_sha256"] == "sha"
    assert [s["name"] for s in v1["sections"]] == [
        "generation_result",
        "evaluation_preview",
    ]


def test_error_path_missing_keys_ok_false_deterministic() -> None:
    snapshot = {"snapshot_id": "sid"}
    out1 = render_minimal_view(snapshot=snapshot)
    out2 = render_minimal_view(snapshot=snapshot)

    assert out1 == out2
    assert out1["ok"] is False
    assert "error" in out1
