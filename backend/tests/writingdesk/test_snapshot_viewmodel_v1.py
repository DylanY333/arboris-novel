from __future__ import annotations

import hashlib
import json

from app.services.writingdesk.snapshot_viewmodel_v1 import build_snapshot_viewmodel


def _stable_json(value) -> str:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), default=str)


def _canonical_snapshot():
    evaluation_preview = {
        "score": 1,
        "revision_suggestions": ["tighten opening", "fix pacing"],
        "evaluator_hints": ["clarify motive"],
    }
    return {
        "task_id": "NS-PE-911-E2E-FullLoop-v1",
        "snapshot_id": "sid",
        "snapshot_sha256": "sha",
        "payload_v3": {
            "template_context": {},
            "orchestrator_context": {},
            "evaluator_context": evaluation_preview,
        },
        "rendered": {
            "final_prompt": "hello",
            "snapshot": {
                "template_context": {},
                "orchestrator_context": {},
                "evaluator_context": evaluation_preview,
            },
            "generation_result": {"text": "hello"},
            "evaluation_preview": evaluation_preview,
            "revision_suggestions": ["WRONG_SOURCE"],
            "evaluator_hints": ["WRONG_HINT"],
        },
        "meta": {
            "evaluation_source": "payload_v3.evaluator_context",
            "evaluation_hash": hashlib.sha256(_stable_json(evaluation_preview).encode("utf-8")).hexdigest(),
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


def test_happy_path_viewmodel_is_deterministic_and_shape_fixed() -> None:
    snapshot = _canonical_snapshot()

    v1 = build_snapshot_viewmodel(snapshot=snapshot)
    v2 = build_snapshot_viewmodel(snapshot=snapshot)

    assert v1 == v2
    assert v1["ok"] is True
    assert set(v1.keys()) == {"ok", "header", "content", "evaluation", "revision", "next_gen_seed"}
    assert set(v1["header"].keys()) == {"snapshot_id", "snapshot_sha256"}
    assert set(v1["content"].keys()) == {"generation_result"}
    assert set(v1["evaluation"].keys()) == {"preview"}
    assert v1["revision"]["primary_sink"] == "revision_checklist"
    assert v1["revision"]["checklist"] == [
        "tighten opening",
        "fix pacing",
        "clarify motive",
    ]
    assert v1["revision"]["meta"] == {
        "snapshot_id": "sid",
        "evaluation_hash": hashlib.sha256(_stable_json(snapshot["rendered"]["evaluation_preview"]).encode("utf-8")).hexdigest(),
        "next_gen_candidate": False,
    }
    assert v1["next_gen_seed"] == {
        "present": True,
        "enabled": False,
        "consumed": False,
    }


def test_error_path_wraps_error_as_is() -> None:
    snapshot = {"task_id": "NS-PE-911-E2E-FullLoop-v1", "snapshot_id": "sid"}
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
