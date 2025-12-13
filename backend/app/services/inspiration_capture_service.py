from __future__ import annotations

from typing import List

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.inspiration import HighlightNode as HighlightNodeModel
from ..models.inspiration import InspirationCaptured, ScenarioTemplate as ScenarioTemplateModel
from ..schemas.inspiration import (
    HighlightNode,
    InspirationCaptureRequest,
    InspirationCaptureResult,
    ScenarioTemplate,
)


class InspirationCaptureService:
    """最小版靈感捕捉：把輸入文本拆成高光+情節模板並入庫。"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def capture(self, user_id: int, payload: InspirationCaptureRequest) -> InspirationCaptureResult:
        text = (payload.raw_text or "").strip()
        if not text:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="raw_text 不可為空")

        record = InspirationCaptured(
            user_id=user_id,
            source_type=payload.source_type,
            source_url=payload.source_url,
            raw_text=text,
            tags=payload.tags,
        )
        self.session.add(record)
        await self.session.flush()

        highlights = self._build_highlights(record.id, text)
        templates = self._build_templates(record.id, text)

        self.session.add_all(highlights + templates)
        await self.session.commit()

        highlight_schema = [HighlightNode.model_validate(h) for h in highlights]
        template_schema = [ScenarioTemplate.model_validate(t) for t in templates]
        return InspirationCaptureResult(
            inspiration_id=record.id,
            highlights=highlight_schema,
            templates=template_schema,
        )

    def _build_highlights(self, inspiration_id: int, text: str) -> List[HighlightNodeModel]:
        sentences = [seg.strip() for seg in text.replace("！", "。").replace("?", "。").split("。") if seg.strip()]
        samples = sentences[:3] or [text[:120]]
        highlights: List[HighlightNodeModel] = []
        for idx, sentence in enumerate(samples):
            node = HighlightNodeModel(
                inspiration_id=inspiration_id,
                type="conflict_peak" if idx == 0 else "punchline",
                text=sentence,
                strength=0.8 - idx * 0.1,
                meta={"source": "capture_stub"},
            )
            highlights.append(node)
        return highlights

    def _build_templates(self, inspiration_id: int, text: str) -> List[ScenarioTemplateModel]:
        summary = text[:200]
        template = ScenarioTemplateModel(
            inspiration_id=inspiration_id,
            title="速寫情節",
            summary=summary,
            roles={"protagonist": "角色 A", "antagonist": "角色 B"},
            conflict="一場臨界衝突需要解決",
            meta={"source": "capture_stub"},
        )
        return [template]
