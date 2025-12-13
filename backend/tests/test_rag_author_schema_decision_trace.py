from app.schemas.rag_author import AuthorOrchestratorV3Context, RagAuthorSceneV3Response


def test_decision_trace_omitted_when_none() -> None:
    context = AuthorOrchestratorV3Context()
    payload = RagAuthorSceneV3Response(project_id="proj-omit", orchestrator_context=context)

    dump = payload.model_dump(exclude_none=True)

    assert "decision_trace" not in dump["orchestrator_context"]


def test_decision_trace_included_when_set() -> None:
    trace = {"path": ["rank", "select"]}
    context = AuthorOrchestratorV3Context(decision_trace=trace)
    payload = RagAuthorSceneV3Response(project_id="proj-include", orchestrator_context=context)

    dump = payload.model_dump(exclude_none=True)

    assert dump["orchestrator_context"]["decision_trace"] == trace
