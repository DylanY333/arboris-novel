from __future__ import annotations

from app.services.writingdesk.consume_snapshot_api_v1 import get_consumed_snapshot


def test_happy_path_returns_expected_shape_and_ok_true() -> None:
    snapshot = {
        "snapshot_id": "sid",
        "snapshot_sha256": "sha",
        "generation_result": {"x": 1},
        "evaluation_preview": {"y": 2},
    }
    out = get_consumed_snapshot(snapshot=snapshot)
    assert out["ok"] is True
    assert set(out.keys()) == {
        "ok",
        "snapshot_id",
        "snapshot_sha256",
        "generation_result",
        "evaluation_preview",
    }


def test_missing_keys_returns_ok_false_and_error_shape() -> None:
    snapshot = {"snapshot_id": "sid"}
    out = get_consumed_snapshot(snapshot=snapshot)
    assert out["ok"] is False
    assert out["error"] == "missing_fields"
    assert out["missing"] == [
        "snapshot_sha256",
        "generation_result",
        "evaluation_preview",
    ]
