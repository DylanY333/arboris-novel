from __future__ import annotations

from app.schemas.openclaw_assistant import OpenClawAssistantRequest
from app.services import openclaw_assistant_service as svc_mod


def test_build_response_deterministic_snapshot(monkeypatch):
    monkeypatch.setattr(
        svc_mod,
        "build_prompt_blocks",
        lambda *, payload_v3: {
            "ok": True,
            "blocks": [
                {
                    "block_type": "system",
                    "content": "SYSTEM",
                    "source": "hot_core",
                    "sha256": "abc",
                }
            ],
            "meta": {"category": payload_v3.get("scene_type", "scene")},
        },
    )
    payload = OpenClawAssistantRequest(
        project_id="proj-1",
        novel_id="novel-1",
        chapter_id="ch-1",
        scene_id="scene-1",
        intent="draft",
        payload_v3_ref={"scene_type": "scene"},
        constraints={"tone": "dark"},
        safety_mode="snapshot_only",
    )

    service = svc_mod.OpenClawAssistantService()
    out1 = service.build_response(payload)
    out2 = service.build_response(payload)

    assert out1.prompt_blocks == out2.prompt_blocks
    assert out1.tool_calls[0].tool == "prompt_orchestrator_hotcore_v1"
    assert out1.intent_label_zh == "正文草擬"
    assert out1.memory_reads[0].scope == "project_snapshot"
    assert out1.mutation_plan_ref.writeback == "none"
    assert out1.rollbackability.status == "不適用"
    assert out1.evidence_ref["safety_mode"] == "snapshot_only"


def test_prompt_review_adds_governed_risk_and_rollback(monkeypatch):
    monkeypatch.setattr(
        svc_mod,
        "build_prompt_blocks",
        lambda *, payload_v3: {"ok": True, "blocks": [], "meta": {"scene_type": payload_v3["scene_type"]}},
    )
    payload = OpenClawAssistantRequest(
        project_id="proj-2",
        chapter_id="ch-2",
        intent="prompt_review",
        payload_v3_ref={"scene_type": "scene"},
        constraints={},
        safety_mode="execute_guarded",
    )

    out = svc_mod.OpenClawAssistantService().build_response(payload)

    assert "prompt_review_requires_reviewer_verdict" in out.risk_flags
    assert "execute_guarded_requires_entrypoint_gate" in out.risk_flags
    assert out.mutation_plan_ref.writeback == "proposal_only"
    assert out.mutation_plan_ref.requires_reviewer_verdict is True
    assert out.rollbackability.rollback_required is True


def test_hook_repair_adds_hook_actions(monkeypatch):
    monkeypatch.setattr(
        svc_mod,
        "build_prompt_blocks",
        lambda *, payload_v3: {"ok": True, "blocks": [], "meta": {"scene_type": payload_v3["scene_type"]}},
    )
    payload = OpenClawAssistantRequest(
        project_id="proj-3",
        chapter_id="ch-3",
        intent="hook_repair",
        payload_v3_ref={"scene_type": "scene"},
        constraints={},
        safety_mode="execute_guarded",
    )

    out = svc_mod.OpenClawAssistantService().build_response(payload)

    assert any(action.action == "query_open_hooks" for action in out.hook_actions)
    assert any(read.scope == "hook_chain_ledger" for read in out.memory_reads)
