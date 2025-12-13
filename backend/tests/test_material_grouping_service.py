from __future__ import annotations

from app.schemas.rag_author import AuthorOrchestratorV3Context, OrchestratorV3Candidate, RagAuthorSceneV3Response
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


def test_group_materials_returns_canonical_groups_and_passthrough():
    orchestrator_context = AuthorOrchestratorV3Context()
    payload = RagAuthorSceneV3Response(
        project_id="proj-1",
        scene_type="intro",
        template_candidates=[_candidate("tpl-1"), _candidate("tpl-2")],
        orchestrator_context=orchestrator_context,
    )

    grouped = group_materials(payload)

    assert list(grouped.keys()) == CANONICAL_GROUP_ORDER
    assert [tpl.template_id for tpl in grouped["template_context"]] == ["tpl-1", "tpl-2"]
    assert grouped["character_context"] == []
    assert grouped["worldbook_context"] == []
    assert grouped["prior_events"] == []
    assert grouped["constraints"] == []
    assert orchestrator_context.warnings is None
    assert "metadata" not in grouped and "warnings" not in grouped


def test_group_materials_is_deterministic():
    orchestrator_context = AuthorOrchestratorV3Context()
    payload = RagAuthorSceneV3Response(
        project_id="proj-2",
        template_candidates=[_candidate("tpl-1"), _candidate("tpl-2")],
        orchestrator_context=orchestrator_context,
    )

    first = group_materials(payload)
    second = group_materials(payload)

    assert first == second
    assert orchestrator_context.warnings is None


def test_unknown_material_dropped_and_warning_recorded():
    orchestrator_context = AuthorOrchestratorV3Context()
    raw_materials = {
        "payload_v3": {
            "template_context": [{"template_id": "tpl-1"}],
            "experimental_context": [{"note": "mystery"}],
            "orchestrator_context": orchestrator_context,
        }
    }

    grouped = group_materials(raw_materials)

    assert list(grouped.keys()) == CANONICAL_GROUP_ORDER
    assert orchestrator_context.warnings is not None
    assert len(orchestrator_context.warnings) == 1
    warning = orchestrator_context.warnings[0]
    assert warning["code"] == "unknown_material"
    assert set(warning.keys()) == {"code", "message", "group_key", "item_id"}
    assert warning["group_key"] == "experimental_context"
    assert warning["item_id"] == "experimental_context:0"
    assert "metadata" not in grouped and "warnings" not in grouped


def test_prior_events_missing_event_id_dropped_with_warning():
    orchestrator_context = AuthorOrchestratorV3Context()
    raw_materials = {
        "payload_v3": {
            "prior_events": [
                {"event_id": "evt-1", "summary": "kept"},
                {"summary": "dropped"},
            ],
            "orchestrator_context": orchestrator_context,
        }
    }

    grouped = group_materials(raw_materials)

    assert grouped["prior_events"] == [{"event_id": "evt-1", "summary": "kept"}]
    assert orchestrator_context.warnings is not None
    assert len(orchestrator_context.warnings) == 1
    warning = orchestrator_context.warnings[0]
    assert warning["code"] == "missing_event_id"
    assert set(warning.keys()) == {"code", "message", "group_key", "item_id"}
    assert warning["group_key"] == "prior_events"
    assert warning["item_id"] == "prior_events:1"


def test_prior_events_scene_id_only_dropped_and_warned():
    orchestrator_context = AuthorOrchestratorV3Context()
    raw_materials = {
        "payload_v3": {
            "prior_events": [
                {"scene_id": "scene-1", "summary": "should be dropped"},
            ],
            "orchestrator_context": orchestrator_context,
        }
    }

    grouped = group_materials(raw_materials)

    assert grouped["prior_events"] == []
    assert orchestrator_context.warnings is not None
    assert len(orchestrator_context.warnings) == 1
    warning = orchestrator_context.warnings[0]
    assert warning["code"] == "missing_event_id"
    assert set(warning.keys()) == {"code", "message", "group_key", "item_id"}
    assert warning["group_key"] == "prior_events"
    assert warning["item_id"] == "prior_events:0"
    assert "warnings" not in grouped


def test_prior_events_with_event_id_keeps_items_without_empty_warnings():
    orchestrator_context = AuthorOrchestratorV3Context()
    raw_materials = {
        "payload_v3": {
            "prior_events": [{"event_id": "evt-keep", "summary": "kept"}],
            "constraints": ["keep-constraints"],
            "orchestrator_context": orchestrator_context,
        }
    }

    grouped = group_materials(raw_materials)

    assert list(grouped.keys()) == CANONICAL_GROUP_ORDER
    assert grouped["prior_events"] == [{"event_id": "evt-keep", "summary": "kept"}]
    assert grouped["constraints"] == ["keep-constraints"]
    assert orchestrator_context.warnings is None
