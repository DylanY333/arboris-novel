from __future__ import annotations

from app.services.writingdesk.e2e_smoke_v1 import run_writingdesk_smoke


def test_happy_path_smoke_ok_true() -> None:
    snapshot = {
        "snapshot_id": "sid",
        "snapshot_sha256": "sha",
        "generation_result": {"text": "hello"},
        "evaluation_preview": {"score": 1},
    }
    out = run_writingdesk_smoke(snapshot=snapshot)
    assert out["ok"] is True
    assert out["snapshot_sha256"] == "sha"
    assert out["view"]["ok"] is True


def test_determinism_same_fixture_deep_equal() -> None:
    snapshot = {
        "snapshot_id": "sid",
        "snapshot_sha256": "sha",
        "generation_result": {"text": "hello"},
        "evaluation_preview": {"score": 1},
    }
    o1 = run_writingdesk_smoke(snapshot=snapshot)
    o2 = run_writingdesk_smoke(snapshot=snapshot)
    assert o1 == o2
