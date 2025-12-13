import json

import pytest

from app.services.evaluation_service import EvaluationService, EvaluationPayload


def test_compute_basic_metrics():
    service = EvaluationService()
    text = "主角林動遵守門規，沒有違反任何戒律，並提到了元符與祖地。"
    metrics = service.compute_basic_metrics(
        chapter_text=text,
        anchors=["林動", "元符"],
        rules=["禁咒"],
        evidence_chunks=["祖地"],
    )
    assert metrics["anchor_hit_rate"] == 1.0  # 2/2
    assert metrics["rule_violation_count"] == 0
    assert metrics["evidence_coverage"] == 1.0
    assert metrics["drift_score"] is not None


@pytest.mark.asyncio
async def test_evaluate_chapter_without_llm_returns_basic_metrics():
    service = EvaluationService(llm_service=None, prompt_service=None)
    payload = EvaluationPayload(
        project_id="p1",
        chapter_text="角色沒有觸犯戒律，提到了城邦與盟約。",
        metadata={"anchors": ["城邦"], "rules": ["禁咒"], "evidence_chunks": ["盟約"]},
    )
    result = await service.evaluate_chapter(payload)
    # 因無 LLM，應回傳基礎指標與 passed 判斷
    assert result.findings["anchor_hit_rate"] == 1.0
    assert result.findings["rule_violation_count"] == 0
    assert result.findings["evidence_coverage"] == 1.0
    assert result.passed is True


@pytest.mark.asyncio
async def test_evaluation_llm_score_fallback_and_metadata():
    class StubPromptService:
        async def get_prompt(self, name: str):
            return "you are evaluation" if name == "evaluation" else None

    class StubLLMService:
        def __init__(self):
            self.captured_meter = None
            self.captured_flow = None

        async def get_llm_response(self, *, meter_metadata=None, flow=None, **kwargs):
            self.captured_meter = meter_metadata
            self.captured_flow = flow
            content = json.dumps({"passed": True, "findings": {"note": "ok"}, "score": None})
            usage_meta = {"stage": meter_metadata.get("stage") if meter_metadata else None, "flow": flow}
            return content, usage_meta

    llm = StubLLMService()
    prompt_service = StubPromptService()
    service = EvaluationService(llm_service=llm, prompt_service=prompt_service)
    payload = EvaluationPayload(
        project_id="p1",
        chapter_text="城邦遭受攻擊但守住了。",
        metadata={"anchors": ["城邦"], "mode": "writing"},
    )

    result = await service.evaluate_chapter(payload)

    assert result.score == result.findings["drift_score"] == 0.0
    assert llm.captured_meter["stage"] == "orchestrator.evaluation"
    assert llm.captured_meter["flow"] == "evaluation"
    assert llm.captured_flow == "evaluation"
    assert result.usage_meta["stage"] == "orchestrator.evaluation"
    assert result.usage_meta["flow"] == "evaluation"
