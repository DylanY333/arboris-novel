from __future__ import annotations

from typing import List

from sqlalchemy.ext.asyncio import AsyncSession

from ..models import PlotEdge, PlotNode, StorylineMap
from ..schemas.dramatic import PlotEdgeCreate, PlotEdgeRead, PlotNodeCreate, PlotNodeRead, StorylineMapCreate, StorylineMapRead


class PlotGraphService:
    """寫入/更新深層劇情圖的薄封裝，便於未來替換儲存層。"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def add_nodes(self, payloads: List[PlotNodeCreate]) -> List[PlotNodeRead]:
        records: list[PlotNode] = []
        for item in payloads:
            record = PlotNode(
                project_id=item.project_id,
                chapter_id=item.chapter_id,
                title=item.title,
                summary=item.summary,
                node_type=item.node_type,
                sequence_label=item.sequence_label,
                storyline=item.storyline,
                time_marker=item.time_marker,
                metadata_json=item.metadata,
            )
            self.session.add(record)
            records.append(record)
        await self.session.commit()
        for record in records:
            await self.session.refresh(record)
        return [PlotNodeRead.model_validate(r) for r in records]

    async def add_edges(self, payloads: List[PlotEdgeCreate]) -> List[PlotEdgeRead]:
        records: list[PlotEdge] = []
        for item in payloads:
            record = PlotEdge(
                project_id=item.project_id,
                src_id=item.src_id,
                dst_id=item.dst_id,
                rel=item.rel,
                weight=item.weight,
                note=item.note,
                metadata_json=item.metadata,
            )
            self.session.add(record)
            records.append(record)
        await self.session.commit()
        for record in records:
            await self.session.refresh(record)
        return [PlotEdgeRead.model_validate(r) for r in records]

    async def add_storylines(self, payloads: List[StorylineMapCreate]) -> List[StorylineMapRead]:
        records: list[StorylineMap] = []
        for item in payloads:
            record = StorylineMap(
                project_id=item.project_id,
                chapter_id=item.chapter_id,
                storyline=item.storyline,
                summary=item.summary,
                metadata_json=item.metadata,
            )
            self.session.add(record)
            records.append(record)
        await self.session.commit()
        for record in records:
            await self.session.refresh(record)
        return [StorylineMapRead.model_validate(r) for r in records]
