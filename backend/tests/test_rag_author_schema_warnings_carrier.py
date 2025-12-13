from app.schemas.rag_author import AuthorOrchestratorV3Context, RagAuthorSceneV3Response


def test_warnings_omitted_when_none() -> None:
    context = AuthorOrchestratorV3Context()
    payload = RagAuthorSceneV3Response(project_id="proj-omit", orchestrator_context=context)

    dump = payload.model_dump(exclude_none=True)

    assert "warnings" not in dump["orchestrator_context"]


def test_warnings_included_when_set() -> None:
    warnings = [
        {"code": "W001", "message": "test warning", "group_key": "grp-1", "item_id": "item-1"}
    ]
    context = AuthorOrchestratorV3Context(warnings=warnings)
    payload = RagAuthorSceneV3Response(project_id="proj-include", orchestrator_context=context)

    dump = payload.model_dump(exclude_none=True)

    assert dump["orchestrator_context"]["warnings"] == warnings


def test_no_other_warning_carriers() -> None:
    warnings = [
        {
            "code": "W002",
            "message": "another warning",
            "group_key": "grp-2",
            "item_id": "item-2",
        }
    ]
    payload = RagAuthorSceneV3Response(
        project_id="proj-no-other",
        orchestrator_context=AuthorOrchestratorV3Context(warnings=warnings),
    )

    dump = payload.model_dump(exclude_none=True)

    assert "warnings" not in dump
    assert "warnings" not in dump.get("metadata", {})
    assert dump["orchestrator_context"]["warnings"] == warnings
