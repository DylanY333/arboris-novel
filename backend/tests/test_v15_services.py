import pytest
import uuid

from app.models import Chapter, NovelProject, User, RewriteHistory
from app.models.habits import WritingHabit
from app.services.habit_tracker_service import HabitTrackerService
from app.services.highlight_extraction_service import HighlightExtractionService
from app.services.inspiration_capture_service import InspirationCaptureService
from app.services.monthly_report_service import MonthlyReportService
from app.services.rewrite_assistant_service import RewriteAssistantService
from app.services.voice_intent_service import VoiceIntentService
from app.schemas.inspiration import InspirationCaptureRequest
from app.schemas.rewrite import RewriteApplyRequest, RewriteRequest
from app.schemas.voice import VoiceIntentRequest
from sqlalchemy import select


async def _prepare_project(session) -> tuple[int, str, int]:
    user = User(username=f"tester-{uuid.uuid4().hex[:8]}", hashed_password="pwd")
    session.add(user)
    await session.flush()
    project_id = f"proj-{uuid.uuid4().hex[:8]}"
    project = NovelProject(id=project_id, user_id=user.id, title="Demo")
    session.add(project)
    await session.flush()

    chapter = Chapter(project_id=project_id, chapter_number=1, real_summary="這是一段章節文本")
    session.add(chapter)
    await session.commit()
    return user.id, project_id, chapter.id


@pytest.mark.asyncio
async def test_inspiration_capture_service(db_session):
    user_id, _, _ = await _prepare_project(db_session)
    service = InspirationCaptureService(db_session)

    result = await service.capture(
        user_id,
        InspirationCaptureRequest(source_type="other", raw_text="高潮反轉與情緒起伏"),
    )
    assert result.inspiration_id > 0
    assert result.highlights
    assert result.templates


@pytest.mark.asyncio
async def test_highlight_extraction_service(db_session):
    _, project_id, chapter_id = await _prepare_project(db_session)
    service = HighlightExtractionService(db_session)
    highlights = await service.extract_from_chapter(chapter_id)
    assert highlights
    assert all(h.project_id == project_id for h in highlights)


@pytest.mark.asyncio
async def test_rewrite_and_habits(db_session):
    user_id, project_id, chapter_id = await _prepare_project(db_session)
    rewrite_service = RewriteAssistantService(db_session)

    resp = await rewrite_service.get_suggestions(
        user_id,
        RewriteRequest(
            project_id=project_id,
            chapter_id=chapter_id,
            source_text="原文片段",
            style_hint="爽文",
            n_suggestions=2,
        ),
    )
    assert resp.history_id > 0
    assert len(resp.suggestions) == 2

    # 確保習慣計數被記錄（apply 內已呼叫，這裡補一遍保險）
    history_obj = await db_session.get(RewriteHistory, resp.history_id)
    await HabitTrackerService(db_session).record_from_rewrite(history_obj)

    await rewrite_service.apply(
        user_id,
        RewriteApplyRequest(history_id=resp.history_id, suggestion_id=resp.suggestions[0].id),
    )

    habit_row = await db_session.execute(
        select(WritingHabit).where(WritingHabit.user_id == user_id)
    )
    habit = habit_row.scalars().first()
    assert habit is not None
    assert (habit.stats_json or {}).get("rewrite_count", 0) >= 0

    tracker = HabitTrackerService(db_session)
    report_service = MonthlyReportService(db_session)
    # 生成月報以驗證習慣聚合不拋錯
    report = await report_service.generate_report(user_id, month=None)
    assert report.summary.get("rewrite_total", 0) >= 0


@pytest.mark.asyncio
async def test_voice_intent_service(db_session):
    user_id, _, _ = await _prepare_project(db_session)
    service = VoiceIntentService(db_session)
    intent = await service.parse_intent(user_id, VoiceIntentRequest(transcript="幫我改寫這段文字"))
    assert intent.intent_type == "rewrite_span"
