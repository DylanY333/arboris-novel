from __future__ import annotations

from app.services.writingdesk.consume_snapshot_v1 import read_snapshot_v1


def test_happy_path_returns_required_fields():
    snap = {
        "snapshot_id": "s1",
        "snapshot_sha256": "abc",
        "generation_result": {"text": "hi"},
        "evaluation_preview": {"score": 1},
    }
    out = read_snapshot_v1(snapshot=snap)
    assert out["ok"] is True
    assert out["snapshot_id"] == "s1"
    assert out["snapshot_sha256"] == "abc"
    assert "generation_result" in out
    assert "evaluation_preview" in out


def test_deterministic_two_runs_deep_equal():
    snap = {
        "snapshot_id": "s1",
        "snapshot_sha256": "abc",
        "generation_result": {"text": "hi"},
        "evaluation_preview": {"score": 1},
    }
    a = read_snapshot_v1(snapshot=snap)
    b = read_snapshot_v1(snapshot=snap)
    assert a == b
