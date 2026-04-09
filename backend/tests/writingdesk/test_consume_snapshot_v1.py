from __future__ import annotations

from app.services.writingdesk.consume_snapshot_v1 import read_snapshot_v1


def _canonical_snapshot():
    return {
        "task_id": "NS-PE-911-E2E-FullLoop-v1",
        "snapshot_id": "s1",
        "snapshot_sha256": "abc",
        "payload_v3": {
            "template_context": {},
            "orchestrator_context": {},
            "evaluator_context": {"score": 1},
        },
        "rendered": {
            "final_prompt": "hello",
            "snapshot": {
                "template_context": {},
                "orchestrator_context": {},
                "evaluator_context": {"score": 1},
            },
            "generation_result": {"text": "hi"},
            "evaluation_preview": {"score": 1},
        },
        "meta": {
            "evaluation_source": "payload_v3.evaluator_context",
            "evaluation_hash": "ehash",
            "snapshot_created_at": "2026-03-18T00:00:00Z",
        },
        "next_gen_seed": {
            "enabled": False,
            "source": "evaluation_preview",
            "revision_ref": None,
            "intent": None,
            "seed_payload_ref": None,
        },
        "sha256": "abc",
    }


def test_happy_path_returns_required_fields():
    snap = _canonical_snapshot()
    out = read_snapshot_v1(snapshot=snap)
    assert out["ok"] is True
    assert out["snapshot_id"] == "s1"
    assert out["snapshot_sha256"] == "abc"
    assert "generation_result" in out
    assert "evaluation_preview" in out


def test_deterministic_two_runs_deep_equal():
    snap = _canonical_snapshot()
    a = read_snapshot_v1(snapshot=snap)
    b = read_snapshot_v1(snapshot=snap)
    assert a == b


def test_fail_closed_when_snapshot_feedback_source_drifts():
    snap = _canonical_snapshot()
    snap["rendered"]["evaluation_preview"] = {"score": 9}

    out = read_snapshot_v1(snapshot=snap)

    assert out["ok"] is False
    assert out["error"] == "evaluation_source_mismatch"


def test_fail_closed_when_next_gen_seed_is_enabled():
    snap = _canonical_snapshot()
    snap["next_gen_seed"]["enabled"] = True

    out = read_snapshot_v1(snapshot=snap)

    assert out["ok"] is False
    assert out["error"] == "next_gen_disabled_in_p7"
