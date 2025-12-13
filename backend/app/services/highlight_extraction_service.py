from __future__ import annotations

from typing import List

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.inspiration import HighlightNode as HighlightNodeModel
from ..models.novel import Chapter, ChapterVersion
from ..schemas.inspiration import HighlightNode


class HighlightExtractionService:
    """針對章節文本的高光抽取（最小 stub：截取重點段落）。"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def extract_from_chapter(self, chapter_id: int) -> List[HighlightNode]:
        chapter = await self.session.get(Chapter, chapter_id)
        if not chapter:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="章節不存在")

        text = await self._load_chapter_text(chapter)
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        samples = lines[:3] or [text[:160] or "（暫無正文，示意高光）"]

        nodes = []
        for idx, snippet in enumerate(samples):
            node = HighlightNodeModel(
                project_id=chapter.project_id,
                chapter_id=chapter.id,
                type="emotional_peak" if idx == 0 else "punchline",
                text=snippet,
                strength=0.9 - idx * 0.1,
                meta={"source": "highlight_stub"},
            )
            nodes.append(node)

        self.session.add_all(nodes)
        await self.session.commit()
        return [HighlightNode.model_validate(n) for n in nodes]

    async def _load_chapter_text(self, chapter: Chapter) -> str:
        if chapter.selected_version_id:
            result = await self.session.execute(
                select(ChapterVersion).where(ChapterVersion.id == chapter.selected_version_id)
            )
            version = result.scalar_one_or_none()
            if version and version.content:
                return version.content
        if chapter.real_summary:
            return chapter.real_summary
        return ""
