from __future__ import annotations

from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import PlotEdge, PlotNode, RelationEdge, StorylineMap
from ..schemas.dramatic import (
    DramaticGraphResponse,
    PlotGraphResponse,
    PlotNodeRead,
    PlotEdgeRead,
    RelationEdgeRead,
    StorylineMapRead,
)


class DramaticGraphService:
    """封裝 relation_edges/plot_nodes/plot_edges/storyline_map 的讀取。"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_relations(self, project_id: str, chapter_id: Optional[int] = None) -> DramaticGraphResponse:
        stmt = select(RelationEdge).where(RelationEdge.project_id == project_id)
        if chapter_id:
            stmt = stmt.where(RelationEdge.chapter_id == chapter_id)
        rows = (await self.session.execute(stmt.order_by(RelationEdge.created_at.desc()))).scalars().all()
        return DramaticGraphResponse(relations=[RelationEdgeRead.model_validate(row) for row in rows])

    async def get_relations_timeline(self, project_id: str) -> DramaticGraphResponse:
        stmt = select(RelationEdge).where(RelationEdge.project_id == project_id).order_by(
            RelationEdge.chapter_id.nulls_last(), RelationEdge.created_at
        )
        rows = (await self.session.execute(stmt)).scalars().all()
        return DramaticGraphResponse(relations=[RelationEdgeRead.model_validate(row) for row in rows])

    async def get_plot_graph(self, project_id: str, chapter_id: Optional[int] = None) -> PlotGraphResponse:
        nodes_stmt = select(PlotNode).where(PlotNode.project_id == project_id)
        edges_stmt = select(PlotEdge).where(PlotEdge.project_id == project_id)
        story_stmt = select(StorylineMap).where(StorylineMap.project_id == project_id)
        if chapter_id:
            nodes_stmt = nodes_stmt.where(PlotNode.chapter_id == chapter_id)
            edges_stmt = edges_stmt.where(PlotEdge.src_id.in_(select(PlotNode.id).where(PlotNode.chapter_id == chapter_id)))
            story_stmt = story_stmt.where(StorylineMap.chapter_id == chapter_id)
        nodes = (await self.session.execute(nodes_stmt.order_by(PlotNode.created_at.desc()))).scalars().all()
        edges = (await self.session.execute(edges_stmt.order_by(PlotEdge.created_at.desc()))).scalars().all()
        stories = (await self.session.execute(story_stmt.order_by(StorylineMap.created_at.desc()))).scalars().all()
        return PlotGraphResponse(
            nodes=[PlotNodeRead.model_validate(n) for n in nodes],
            edges=[PlotEdgeRead.model_validate(e) for e in edges],
            storylines=[StorylineMapRead.model_validate(s) for s in stories],
        )
