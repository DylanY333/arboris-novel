import pytest

from app.services.evaluation_service import EvaluationPayload, EvaluationService


@pytest.mark.asyncio
async def test_evaluation_service_placeholder():
    service = EvaluationService()
    payload = EvaluationPayload(project_id="proj-1", chapter_text="content")
    result = await service.evaluate_chapter(payload)
    # 無 LLM 時回傳基礎指標，不阻塞流程
    assert result.passed is True
    assert result.error is not None
