from __future__ import annotations

from typing import Optional

from sqlalchemy import delete, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import CharacterStateSnapshot, StoryGraphEdge, StoryGraphNode


class StoryGraphRepository:
    """知識圖譜節點、邊與角色狀態的資料訪問層。"""

    def __init__(self, session: AsyncSession):
        self.session = session

    # ------------------------------------------------------------------
    # 節點
    # ------------------------------------------------------------------
    async def create_node(self, **data) -> StoryGraphNode:
        node = StoryGraphNode(**data)
        self.session.add(node)
        await self.session.flush()
        return node

    async def get_node(self, node_id: int) -> Optional[StoryGraphNode]:
        return await self.session.get(StoryGraphNode, node_id)

    async def list_nodes(
        self,
        *,
        project_id: str,
        node_type: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[StoryGraphNode]:
        stmt = select(StoryGraphNode).where(StoryGraphNode.project_id == project_id)

        if node_type:
            stmt = stmt.where(StoryGraphNode.node_type == node_type)

        if search:
            pattern = f"%{search.strip()}%"
            stmt = stmt.where(StoryGraphNode.name.ilike(pattern))

        stmt = stmt.order_by(StoryGraphNode.updated_at.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def update_node(self, node: StoryGraphNode, **data) -> StoryGraphNode:
        for key, value in data.items():
            if hasattr(node, key):
                setattr(node, key, value)
        await self.session.flush()
        return node

    async def delete_node(self, node: StoryGraphNode) -> None:
        await self.session.delete(node)

    # ------------------------------------------------------------------
    # 邊
    # ------------------------------------------------------------------
    async def create_edge(self, **data) -> StoryGraphEdge:
        edge = StoryGraphEdge(**data)
        self.session.add(edge)
        await self.session.flush()
        return edge

    async def get_edge(self, edge_id: int) -> Optional[StoryGraphEdge]:
        return await self.session.get(StoryGraphEdge, edge_id)

    async def list_edges(
        self,
        *,
        project_id: str,
        node_id: Optional[int] = None,
    ) -> list[StoryGraphEdge]:
        stmt = select(StoryGraphEdge).where(StoryGraphEdge.project_id == project_id)
        if node_id is not None:
            stmt = stmt.where(
                or_(
                    StoryGraphEdge.source_node_id == node_id,
                    StoryGraphEdge.target_node_id == node_id,
                )
            )
        stmt = stmt.order_by(StoryGraphEdge.id.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def delete_edge(self, edge: StoryGraphEdge) -> None:
        await self.session.delete(edge)

    async def delete_edges_by_node(self, node_id: int) -> int:
        stmt = delete(StoryGraphEdge).where(
            or_(
                StoryGraphEdge.source_node_id == node_id,
                StoryGraphEdge.target_node_id == node_id,
            )
        )
        result = await self.session.execute(stmt)
        return result.rowcount or 0

    # ------------------------------------------------------------------
    # 角色狀態快照
    # ------------------------------------------------------------------
    async def create_snapshot(self, **data) -> CharacterStateSnapshot:
        snapshot = CharacterStateSnapshot(**data)
        self.session.add(snapshot)
        await self.session.flush()
        return snapshot

    async def get_snapshot(self, snapshot_id: int) -> Optional[CharacterStateSnapshot]:
        return await self.session.get(CharacterStateSnapshot, snapshot_id)

    async def list_snapshots(
        self,
        *,
        project_id: str,
        node_id: Optional[int] = None,
        chapter_id: Optional[int] = None,
    ) -> list[CharacterStateSnapshot]:
        stmt = select(CharacterStateSnapshot).where(CharacterStateSnapshot.project_id == project_id)
        if node_id is not None:
            stmt = stmt.where(CharacterStateSnapshot.node_id == node_id)
        if chapter_id is not None:
            stmt = stmt.where(CharacterStateSnapshot.chapter_id == chapter_id)
        stmt = stmt.order_by(CharacterStateSnapshot.created_at.desc())
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def delete_snapshot(self, snapshot: CharacterStateSnapshot) -> None:
        await self.session.delete(snapshot)
