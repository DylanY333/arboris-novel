from __future__ import annotations

from app.services.writingdesk.consume_snapshot_api_v1 import get_consumed_snapshot


def _canonical_snapshot():
    return {
        "task_id": "NS-PE-911-E2E-FullLoop-v1",
        "snapshot_id": "sid",
        "snapshot_sha256": "sha",
        "payload_v3": {
            "template_context": {},
            "orchestrator_context": {},
            "evaluator_context": {"y": 2},
        },
        "rendered": {
            "final_prompt": "hello",
            "snapshot": {
                "template_context": {},
                "orchestrator_context": {},
                "evaluator_context": {"y": 2},
            },
            "generation_result": {"x": 1},
            "evaluation_preview": {"y": 2},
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
        "sha256": "sha",
    }


def test_happy_path_returns_expected_shape_and_ok_true() -> None:
    snapshot = _canonical_snapshot()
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
    snapshot = {"task_id": "NS-PE-911-E2E-FullLoop-v1", "snapshot_id": "sid"}
    out = get_consumed_snapshot(snapshot=snapshot)
    assert out["ok"] is False
    assert out["error"] == "missing_fields"
    assert out["missing"] == [
        "snapshot_sha256",
        "generation_result",
        "evaluation_preview",
    ]


def test_fail_closed_when_evaluation_source_is_not_payload_v3_evaluator_context() -> None:
    snapshot = _canonical_snapshot()
    snapshot["meta"]["evaluation_source"] = "db"

    out = get_consumed_snapshot(snapshot=snapshot)

    assert out["ok"] is False
    assert out["error"] == "invalid_evaluation_source"
