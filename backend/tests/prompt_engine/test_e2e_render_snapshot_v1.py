from __future__ import annotations

from app.services.prompt_engine.e2e_render_snapshot_v1 import build_e2e_render_snapshot


def test_snapshot_renderer_returns_exact_shape_and_is_deterministic() -> None:
    payload = {
        "template_context": {"a": 1},
        "orchestrator_context": {"b": 2},
        "evaluator_context": {"c": 3},
    }
    out1 = build_e2e_render_snapshot(payload_v3=payload)
    out2 = build_e2e_render_snapshot(payload_v3=payload)

    assert set(out1.keys()) == {"final_prompt", "snapshot"}
    assert out1 == out2
    assert isinstance(out1["final_prompt"], str)
    assert isinstance(out1["snapshot"], dict)


def test_snapshot_renderer_empty_payload_is_ok() -> None:
    out = build_e2e_render_snapshot(payload_v3={})
    assert set(out.keys()) == {"final_prompt", "snapshot"}
    assert isinstance(out["final_prompt"], str)
    assert isinstance(out["snapshot"], dict)
    assert set(out["snapshot"].keys()) == {"template_context", "orchestrator_context", "evaluator_context"}
