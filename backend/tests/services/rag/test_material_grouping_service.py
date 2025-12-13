from __future__ import annotations

from app.schemas.rag_author import (
    AuthorOrchestratorV3Context,
    OrchestratorV3Candidate,
)
from app.services.rag.material_grouping_service import CANONICAL_GROUP_ORDER, group_materials


def _candidate(template_id: str) -> OrchestratorV3Candidate:
    return OrchestratorV3Candidate(
        template_id=template_id,
        scene_type="intro",
        total_score=1.0,
        template_rank_score=0.5,
        intent_match_score=0.5,
        fit_score=0.5,
        evaluator_feedback_score=0.5,
        retrieval_support_score=0.5,
        penalties=[],
        selection_reason="ranked",
    )


def test_grouping_is_deterministic_and_preserves_order():
    context = AuthorOrchestratorV3Context(template_candidates=[_candidate("tpl-1"), _candidate("tpl-2")])
    payload = {
        "payload_v3": {
            "template_context": [],
            "prior_events": [
                {"event_id": "evt-1", "summary": "first"},
                {"event_id": "evt-2", "summary": "second"},
            ],
            "constraints": ["c1", "c2"],
        },
        "orchestrator_context": context,
    }

    first = group_materials(payload)
    second = group_materials(payload)

    assert list(first.keys()) == CANONICAL_GROUP_ORDER
    assert first == second
    assert [tpl.template_id for tpl in first["template_context"]] == ["tpl-1", "tpl-2"]
    assert [event["event_id"] for event in first["prior_events"]] == ["evt-1", "evt-2"]
    assert context.warnings is None


def test_unknown_context_dropped_with_warning():
    context = AuthorOrchestratorV3Context()
    payload = {
        "project_id": "proj-unknown",
        "payload_v3": {"experimental_context": [{"id": "exp-1", "label": "unknown"}]},
        "orchestrator_context": context,
    }

    grouped = group_materials(payload)

    assert list(grouped.keys()) == CANONICAL_GROUP_ORDER
    assert "experimental_context" not in grouped
    assert "warnings" not in grouped
    assert "metadata" not in grouped
    assert context.warnings is not None and len(context.warnings) == 1
    warning = context.warnings[0]
    assert set(warning.keys()) == {"code", "message", "group_key", "item_id"}
    assert warning["group_key"] == "experimental_context"
    assert warning["item_id"] == "exp-1"


def test_prior_events_require_event_id_and_warn_on_drop():
    context = AuthorOrchestratorV3Context()
    prior_events = [
        {"event_id": "evt-keep", "summary": "keep"},
        {"scene_id": "scene-2", "summary": "drop"},
    ]
    payload = {
        "project_id": "proj-prior-events",
        "payload_v3": {"prior_events": prior_events},
        "orchestrator_context": context,
    }

    grouped = group_materials(payload)

    assert grouped["prior_events"] == [prior_events[0]]
    assert context.warnings is not None and len(context.warnings) == 1
    warning = context.warnings[0]
    assert warning["group_key"] == "prior_events"
    assert warning["code"] == "missing_event_id"
    assert warning["item_id"] == "prior_events:1"


def test_no_schema_drift_and_no_empty_warning_list():
    context = AuthorOrchestratorV3Context()
    payload = {
        "project_id": "proj-clean",
        "payload_v3": {
            "template_context": [{"template_id": "tpl-clean"}],
            "character_context": [],
            "worldbook_context": [],
            "prior_events": [],
            "constraints": [],
        },
        "orchestrator_context": context,
    }

    grouped = group_materials(payload)

    assert list(grouped.keys()) == CANONICAL_GROUP_ORDER
    assert set(grouped.keys()) == set(CANONICAL_GROUP_ORDER)
    assert "warnings" not in grouped
    assert "metadata" not in grouped
    assert context.warnings is None
