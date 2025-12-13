import pytest
from sqlalchemy import select

from app.models import PlotNode, RelationEdge
from app.services.orchestrator_service import OrchestratorJob, OrchestratorService


@pytest.mark.asyncio
async def test_orchestrator_service_success_with_stubs(db_session, monkeypatch):
    """
    只測試協調器的流程膠水是否可運行，核心依賴以 stub 取代避免外部資源需求。
    """
    service = OrchestratorService(db_session)

    async def _noop(*args, **kwargs):
        return None

    # 掛上輕量 stub，避免實際調用 LLM/向量檢索/資源計畫
    monkeypatch.setattr(service.novel_service, "ensure_project_owner", _noop)
    async def _stub_plan(job):
        return {"plan": True}

    async def _stub_context(job):
        return {"chunks": []}

    async def _stub_writer(job, plan, ctx):
        return "draft-content", None

    async def _stub_eval(job, draft):
        return None, None

    async def _stub_council(job, draft, eval_result):
        return None

    monkeypatch.setattr(service, "_safe_generate_plan", _stub_plan)
    monkeypatch.setattr(service, "_safe_build_context", _stub_context)
    monkeypatch.setattr(service, "_run_writer", _stub_writer)
    monkeypatch.setattr(service, "_safe_evaluate", _stub_eval)
    monkeypatch.setattr(service, "_maybe_run_council", _stub_council)

    job = OrchestratorJob(
        project_id="proj-1",
        chapter_id=1,
        user_id=42,
        prompt="test",
    )
    result = await service.run_chapter(job)
    assert result.success is True
    assert result.content == "draft-content"
    assert isinstance(result.metadata, dict)
    rel_count = (await db_session.execute(select(RelationEdge))).scalars().all()
    plot_count = (await db_session.execute(select(PlotNode))).scalars().all()
    assert isinstance(rel_count, list)
    assert isinstance(plot_count, list)


@pytest.mark.asyncio
async def test_orchestrator_real_flow_with_llm_stub(db_session, monkeypatch):
    """
    模擬 Writer/Evaluation 返回真實結構，確保 metadata 帶回 evaluation 與 plan/context。
    """
    service = OrchestratorService(db_session)

    async def _noop(*args, **kwargs):
        return None

    async def _stub_plan(job):
        return {"cast": [{"title": "A", "summary": "hero"}]}

    async def _stub_context(job):
        return {"chunks": [{"content": "ref", "chapter_number": 1}]}

    async def _stub_llm(*args, **kwargs):
        # 模擬 writer prompt 返回 JSON 包含 content
        return '{"content":"llm-draft"}', {"prompt_tokens": 10, "completion_tokens": 20}

    async def _stub_eval(payload):
        from app.services.evaluation_service import EvaluationResult

        return EvaluationResult(
            passed=True,
            findings={"ok": True},
            score=0.9,
            error=None,
        ), None

    async def _stub_council(job, draft, eval_result):
        return {"decision": "pass"}

    monkeypatch.setattr(service.novel_service, "ensure_project_owner", _noop)
    monkeypatch.setattr(service, "_safe_generate_plan", _stub_plan)
    monkeypatch.setattr(service, "_safe_build_context", _stub_context)
    monkeypatch.setattr(service.llm_service, "get_llm_response", _stub_llm)
    monkeypatch.setattr(service.evaluation, "evaluate_chapter", _stub_eval)
    monkeypatch.setattr(service, "_maybe_run_council", _stub_council)

    job = OrchestratorJob(
        project_id="proj-2",
        chapter_id=2,
        user_id=7,
        prompt="please write",
        extra={"chapter_title": "Chap2", "enable_council": True},
    )
    result = await service.run_chapter(job)
    assert result.success is True
    assert result.content == "llm-draft"
    assert result.metadata["resource_plan"]["cast"][0]["title"] == "A"
    assert result.metadata["evaluation"]["score"] == 0.9
    assert result.metadata["council_log"]["decision"] == "pass"
