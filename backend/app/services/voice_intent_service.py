from __future__ import annotations

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.voice import VoiceCommand
from ..schemas.voice import VoiceIntent, VoiceIntentRequest
from app.validators.p4_author_visible_gate_v1 import (
    GateViolation,
    P4OutputEnvelope,
    apply_p4_author_visible_gates_v1,
)


class VoiceIntentService:
    """語音指令解析（rule-based stub）。"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def parse_intent(self, user_id: int, payload: VoiceIntentRequest) -> VoiceIntent:
        transcript = (payload.transcript or "").strip()
        if not transcript:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="transcript 不可為空")

        intent_type = self._infer_intent_type(transcript)
        target = {"project_id": payload.project_id, "chapter_id": payload.chapter_id, "cursor_hint": payload.cursor_hint}
        suggestion = None
        if intent_type == "rewrite_span":
            suggestion = "將當前選區改寫，並展示候選"
        elif intent_type == "insert_text":
            suggestion = "插入一句新內容"

        record = VoiceCommand(
            user_id=user_id,
            transcript=transcript,
            intent_json={"intent_type": intent_type, "target": target},
        )
        self.session.add(record)
        await self.session.commit()

        self._gate_author_visible_text(transcript)
        if suggestion:
            self._gate_author_visible_text(suggestion)

        return VoiceIntent(intent_type=intent_type, target=target, suggestion=suggestion)

    def _infer_intent_type(self, transcript: str) -> str:
        lower = transcript.lower()
        if "改寫" in transcript or "rewrite" in lower:
            return "rewrite_span"
        if "插入" in transcript or "加入" in transcript or "insert" in lower:
            return "insert_text"
        if "怎麼" in transcript or "怎樣" in transcript or "suggest" in lower:
            return "ask_advice"
        if "移動" in transcript or "跳到" in transcript or "move" in lower:
            return "move_cursor"
        return "unknown"

    def _gate_author_visible_text(self, text: str) -> None:
        try:
            apply_p4_author_visible_gates_v1(
                P4OutputEnvelope(
                    channel="voice",
                    text=text,
                    is_observation_only=True,
                    advice_mode=False,
                    author_confirmed=False,
                )
            )
        except GateViolation as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="author_visible_gate_fail",
            ) from exc
