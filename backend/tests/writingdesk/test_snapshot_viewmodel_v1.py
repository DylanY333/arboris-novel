from __future__ import annotations

from app.services.writingdesk.snapshot_viewmodel_v1 import build_snapshot_viewmodel


def test_happy_path_viewmodel_is_deterministic_and_shape_fixed() -> None:
    snapshot = {
        "snapshot_id": "sid",
        "snapshot_sha256": "sha",
        "generation_result": {"text": "hello"},
        "evaluation_preview": {"score": 1},
    }

    v1 = build_snapshot_viewmodel(snapshot=snapshot)
    v2 = build_snapshot_viewmodel(snapshot=snapshot)

    assert v1 == v2
    assert v1["ok"] is True
    assert set(v1.keys()) == {"ok", "header", "content", "evaluation"}
    assert set(v1["header"].keys()) == {"snapshot_id", "snapshot_sha256"}
    assert set(v1["content"].keys()) == {"generation_result"}
    assert set(v1["evaluation"].keys()) == {"preview"}


def test_error_path_wraps_error_as_is() -> None:
    snapshot = {"snapshot_id": "sid"}
    out = build_snapshot_viewmodel(snapshot=snapshot)

    assert out["ok"] is False
    assert "error" in out
    assert out["error"]["ok"] is False
    assert out["error"]["error"] == "missing_fields"
    assert out["error"]["missing"] == [
        "snapshot_sha256",
        "generation_result",
        "evaluation_preview",
    ]
