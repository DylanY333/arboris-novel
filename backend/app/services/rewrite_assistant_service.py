from __future__ import annotations

from typing import List

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.novel import Chapter
from ..models.rewrite import RewriteHistory
from ..schemas.rewrite import RewriteApplyRequest, RewriteRequest, RewriteSuggestion, RewriteSuggestionResponse
from .habit_tracker_service import HabitTrackerService


class RewriteAssistantService:
    """改寫助手：產生候選、記錄歷史，並在套用時更新統計。"""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.habit_tracker = HabitTrackerService(session)

    async def get_suggestions(self, user_id: int, payload: RewriteRequest) -> RewriteSuggestionResponse:
        if not payload.source_text.strip():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="source_text 不可為空")

        suggestions = self._generate_stub_suggestions(payload)
        history = RewriteHistory(
            user_id=user_id,
            project_id=payload.project_id,
            chapter_id=payload.chapter_id,
            paragraph_index=payload.paragraph_index,
            sentence_index=payload.sentence_index,
            char_range=payload.char_range,
            original_text=payload.source_text,
            suggestions_json={"items": [s.model_dump() for s in suggestions]},
            style_hint=payload.style_hint,
        )
        self.session.add(history)
        await self.session.commit()
        await self.session.refresh(history)
        return RewriteSuggestionResponse(history_id=history.id, suggestions=suggestions)

    async def apply(self, user_id: int, payload: RewriteApplyRequest) -> None:
        history = await self.session.get(RewriteHistory, payload.history_id)
        if not history or history.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="改寫記錄不存在")

        suggestions = history.suggestions_json.get("items") if history.suggestions_json else []
        target = next((s for s in suggestions if s.get("id") == payload.suggestion_id), None)
        if not target:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="找不到指定候選")

        history.chosen_suggestion_id = payload.suggestion_id

        if history.chapter_id:
            chapter = await self.session.get(Chapter, history.chapter_id)
            if chapter:
                chapter.real_summary = target.get("text") or chapter.real_summary

        await self.session.commit()
        await self.habit_tracker.record_from_rewrite(history)

    def _generate_stub_suggestions(self, payload: RewriteRequest) -> List[RewriteSuggestion]:
        base_styles = ["爽文", "虐文", "反諷"]
        if payload.style_hint and payload.style_hint not in base_styles:
            base_styles.insert(0, payload.style_hint)

        limited = base_styles[: payload.n_suggestions]
        suggestions = []
        for idx, style in enumerate(limited):
            suggestions.append(
                RewriteSuggestion(
                    id=f"cand-{idx+1}",
                    text=f"[{style}] {payload.source_text}",
                    style=style,
                    reason="示意候選，實際可接入 LLM",
                )
            )
        return suggestions
