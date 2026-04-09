from __future__ import annotations

from pathlib import Path

from app.schemas.openclaw_assistant import EvolutionFeedbackEvent, HookChainCreateRequest
from app.services.hook_chain_ledger_service_v2 import HookChainLedgerServiceV2


def test_create_and_resolve_hook(tmp_path: Path):
    ledger = tmp_path / "hook_chain_ledger_v2.json"
    service = HookChainLedgerServiceV2(ledger_path=ledger)

    created = service.create_hook(
        HookChainCreateRequest(
            introduced_chapter="ch-1",
            intensity_score=0.8,
            expected_resolve_chapter="ch-3",
            payoff_type="reveal",
            reader_retention_target=0.75,
            linked_scene_ids=["scene-1"],
        ),
        chapter_id="ch-1",
    )

    assert created.status == "open"
    assert service.stats().open == 1

    resolved = service.resolve_hook(created.hook_id, resolve_chapter="ch-3", payoff_type="twist")
    assert resolved is not None
    assert resolved.status == "resolved"
    assert service.stats().resolved == 1


def test_feedback_event_persists_count(tmp_path: Path):
    ledger = tmp_path / "hook_chain_ledger_v2.json"
    service = HookChainLedgerServiceV2(ledger_path=ledger)

    event = EvolutionFeedbackEvent(
        chapter_id="ch-9",
        reader_retention_score=0.62,
        emotion_density_score=0.71,
        hook_closure_rate=0.3,
        revision_outcome="kept",
        source="assistant",
    )

    count = service.add_feedback_event(event)
    assert count == 1
    count = service.add_feedback_event(event)
    assert count == 2
