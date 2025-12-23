from __future__ import annotations

import hashlib
import json

from app.services.prompt_engine.e2e_full_loop_v1 import replay, run_full_loop


def _stable_json(obj: object) -> str:
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), default=str)


def _sha256(obj: object) -> str:
    return hashlib.sha256(_stable_json(obj).encode("utf-8")).hexdigest()


def test_full_loop_snapshot_shape_and_determinism() -> None:
    payload = {
        "template_context": {"a": 1},
        "orchestrator_context": {"b": 2},
        "evaluator_context": {"c": 3},
        "ignored_extra": {"x": 9},
    }
    out1 = run_full_loop(payload_v3=payload)
    out2 = run_full_loop(payload_v3=payload)

    assert out1 == out2
    assert set(out1.keys()) == {"task_id", "payload_v3", "rendered", "sha256"}
    assert out1["task_id"] == "NS-PE-911-E2E-FullLoop-v1"
    assert out1["payload_v3"] == {
        "template_context": {"a": 1},
        "orchestrator_context": {"b": 2},
        "evaluator_context": {"c": 3},
    }

    expected_sha = _sha256(
        {"task_id": out1["task_id"], "payload_v3": out1["payload_v3"], "rendered": out1["rendered"]}
    )
    assert out1["sha256"] == expected_sha


def test_full_loop_empty_payload_defaults_and_replay() -> None:
    out = run_full_loop(payload_v3={})
    assert out["payload_v3"] == {
        "template_context": {},
        "orchestrator_context": {},
        "evaluator_context": {},
    }

    replayed = replay(out)
    assert replayed == out
