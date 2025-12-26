from __future__ import annotations

import hashlib
import json

from app.services.prompt_engine.full_loop_v1 import run_full_loop


def _stable_json(obj: object) -> str:
    return json.dumps(obj, ensure_ascii=True, sort_keys=True, separators=(",", ":"), default=str)


def _sha256(obj: object) -> str:
    return hashlib.sha256(_stable_json(obj).encode("utf-8")).hexdigest()


def test_full_loop_snapshot_deterministic() -> None:
    payload = {
        "author_input": {"text": "hello"},
        "template_context": {"scene_type": "scene"},
        "orchestrator_context": {"rag_hits": []},
        "evaluator_context": {"ignored": True},
    }

    out1 = run_full_loop(payload_v3=payload)
    out2 = run_full_loop(payload_v3=payload)

    assert out1 == out2
    expected_sha = _sha256(
        {
            "task_id": out1["task_id"],
            "payload_v3": out1["payload_v3"],
            "rendered": out1["rendered"],
            "meta": out1["meta"],
        }
    )
    assert out1["sha256"] == expected_sha


def test_full_loop_payload_whitelist_and_blocks() -> None:
    payload = {
        "author_input": "draft",
        "template_context": {"a": 1},
        "orchestrator_context": {"b": 2},
        "evaluator_context": {"c": 3},
    }

    out = run_full_loop(payload_v3=payload)

    assert out["payload_v3"] == {
        "author_input": "draft",
        "template_context": {"a": 1},
        "orchestrator_context": {"b": 2},
    }
    assert out["meta"]["prompt_blocks_result"]["ok"] is True
    assert out["meta"]["prompt_blocks_result"]["blocks"]
