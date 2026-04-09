from __future__ import annotations

import json

from app.schemas.openclaw_assistant import EvolutionFeedbackEvent, HookChainCreateRequest
from app.services.hook_chain_ledger_service_v2 import HookChainLedgerServiceV2


def test_hook_chain_ledger_open_resolve_and_overdue_stats(tmp_path):
    ledger_path = tmp_path / "hook_chain_ledger_v2.json"
    svc = HookChainLedgerServiceV2(ledger_path=ledger_path)

    created = svc.create_hook(
        HookChainCreateRequest(
            introduced_chapter="ch-1",
            intensity_score=0.8,
            expected_resolve_chapter="ch-3",
            payoff_type="reveal",
            reader_retention_target=0.72,
            linked_scene_ids=["sc-1", "sc-2"],
        ),
        chapter_id="ch-1",
    )

    assert created.status == "open"
    assert created.linked_scene_ids == ["sc-1", "sc-2"]
    assert created.reader_retention_target == 0.72

    # Simulate overdue transition in persisted ledger state.
    state = svc._load_state()
    state["hooks"][0]["status"] = "overdue"
    svc._save_state(state)

    overdue = svc.list_hooks(status="overdue")
    assert len(overdue) == 1
    assert overdue[0].hook_id == created.hook_id

    resolved = svc.resolve_hook(created.hook_id, resolve_chapter="ch-4", payoff_type="twist")
    assert resolved is not None
    assert resolved.status == "resolved"
    assert resolved.resolve_chapter == "ch-4"
    assert resolved.payoff_type == "twist"

    stats = svc.stats()
    assert stats.total == 1
    assert stats.open == 0
    assert stats.resolved == 1
    assert stats.overdue == 0
    assert stats.closure_rate == 1.0


def test_hook_chain_ledger_feedback_event_persisted(tmp_path):
    ledger_path = tmp_path / "hook_chain_ledger_v2.json"
    svc = HookChainLedgerServiceV2(ledger_path=ledger_path)

    event = EvolutionFeedbackEvent(
        chapter_id="ch-2",
        reader_retention_score=0.66,
        emotion_density_score=0.71,
        hook_closure_rate=0.5,
        revision_outcome="improved",
        source="assistant",
    )

    count = svc.add_feedback_event(event)
    assert count == 1

    raw = json.loads(ledger_path.read_text(encoding="utf-8"))
    assert len(raw.get("feedback_events", [])) == 1
    assert raw["feedback_events"][0]["chapter_id"] == "ch-2"
    assert raw["feedback_events"][0]["source"] == "assistant"
