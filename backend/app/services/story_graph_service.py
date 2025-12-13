from __future__ import annotations

from typing import List, Optional

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import CharacterStateSnapshot, Chapter, NovelProject, StoryGraphEdge, StoryGraphNode
from ..repositories.story_graph_repository import StoryGraphRepository
from ..schemas.story_graph import (
    CharacterStateSnapshotCreate,
    CharacterStateSnapshotRead,
    StoryGraphEdgeCreate,
    StoryGraphEdgeRead,
    StoryGraphNodeCreate,
    StoryGraphNodeRead,
    StoryGraphNodeUpdate,
)


class StoryGraphService:
    """知識圖譜節點、邊與角色狀態快照服務。"""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.repo = StoryGraphRepository(session)

    # ------------------------------------------------------------------
    # 節點
    # ------------------------------------------------------------------
    async def create_node(self, user_id: int, payload: StoryGraphNodeCreate) -> StoryGraphNodeRead:
        await self._ensure_project_owner(payload.project_id, user_id)
        data = payload.model_dump()
        data["user_id"] = user_id
        node = await self.repo.create_node(**data)
        await self.session.commit()
        return StoryGraphNodeRead.model_validate(node)

    async def list_nodes(
        self,
        user_id: int,
        *,
        project_id: str,
        node_type: Optional[str] = None,
        search: Optional[str] = None,
    ) -> List[StoryGraphNodeRead]:
        await self._ensure_project_owner(project_id, user_id)
        nodes = await self.repo.list_nodes(project_id=project_id, node_type=node_type, search=search)
        return [StoryGraphNodeRead.model_validate(node) for node in nodes]

    async def update_node(self, user_id: int, node_id: int, payload: StoryGraphNodeUpdate) -> StoryGraphNodeRead:
        node = await self.repo.get_node(node_id)
        self._ensure_node_access(node, user_id)
        data = payload.model_dump(exclude_unset=True)
        if "project_id" in data and data["project_id"] != node.project_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="不可更換節點所屬專案")
        await self.repo.update_node(node, **data)
        await self.session.commit()
        return StoryGraphNodeRead.model_validate(node)

    async def delete_node(self, user_id: int, node_id: int) -> None:
        node = await self.repo.get_node(node_id)
        self._ensure_node_access(node, user_id)
        await self.repo.delete_node(node)
        await self.session.commit()

    # ------------------------------------------------------------------
    # 邊
    # ------------------------------------------------------------------
    async def create_edge(self, user_id: int, payload: StoryGraphEdgeCreate) -> StoryGraphEdgeRead:
        await self._ensure_project_owner(payload.project_id, user_id)
        source = await self.repo.get_node(payload.source_node_id)
        target = await self.repo.get_node(payload.target_node_id)
        self._ensure_node_access(source, user_id)
        self._ensure_node_access(target, user_id)
        if source.project_id != payload.project_id or target.project_id != payload.project_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="節點不屬於指定專案")

        data = payload.model_dump()
        data["user_id"] = user_id
        edge = await self.repo.create_edge(**data)
        await self.session.commit()
        return StoryGraphEdgeRead.model_validate(edge)

    async def list_edges(
        self,
        user_id: int,
        *,
        project_id: str,
        node_id: Optional[int] = None,
    ) -> List[StoryGraphEdgeRead]:
        await self._ensure_project_owner(project_id, user_id)
        edges = await self.repo.list_edges(project_id=project_id, node_id=node_id)
        return [StoryGraphEdgeRead.model_validate(edge) for edge in edges]

    async def delete_edge(self, user_id: int, edge_id: int) -> None:
        edge = await self.repo.get_edge(edge_id)
        self._ensure_edge_access(edge, user_id)
        await self.repo.delete_edge(edge)
        await self.session.commit()

    # ------------------------------------------------------------------
    # 角色狀態快照
    # ------------------------------------------------------------------
    async def create_snapshot(
        self,
        user_id: int,
        payload: CharacterStateSnapshotCreate,
    ) -> CharacterStateSnapshotRead:
        await self._ensure_project_owner(payload.project_id, user_id)
        node = await self.repo.get_node(payload.node_id)
        self._ensure_node_access(node, user_id)
        if node.node_type != "character":
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="僅角色節點可建立狀態快照")

        if payload.chapter_id is not None:
            await self._ensure_chapter_belongs_to_project(payload.chapter_id, payload.project_id)

        data = payload.model_dump()
        data["user_id"] = user_id
        snapshot = await self.repo.create_snapshot(**data)
        await self.session.commit()
        return CharacterStateSnapshotRead.model_validate(snapshot)

    async def list_snapshots(
        self,
        user_id: int,
        *,
        project_id: str,
        node_id: Optional[int] = None,
        chapter_id: Optional[int] = None,
    ) -> List[CharacterStateSnapshotRead]:
        await self._ensure_project_owner(project_id, user_id)
        snapshots = await self.repo.list_snapshots(project_id=project_id, node_id=node_id, chapter_id=chapter_id)
        return [CharacterStateSnapshotRead.model_validate(item) for item in snapshots]

    async def delete_snapshot(self, user_id: int, snapshot_id: int) -> None:
        snapshot = await self.repo.get_snapshot(snapshot_id)
        self._ensure_snapshot_access(snapshot, user_id)
        await self.repo.delete_snapshot(snapshot)
        await self.session.commit()

    # ------------------------------------------------------------------
    # 私有工具
    # ------------------------------------------------------------------
    async def _ensure_project_owner(self, project_id: str, user_id: int) -> NovelProject:
        project = await self.session.get(NovelProject, project_id)
        if not project:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="專案不存在")
        if project.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="無權存取該專案")
        return project

    def _ensure_node_access(self, node: Optional[StoryGraphNode], user_id: int) -> None:
        if not node:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="節點不存在")
        if node.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="無權操作該節點")

    def _ensure_edge_access(self, edge: Optional[StoryGraphEdge], user_id: int) -> None:
        if not edge:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="關係不存在")
        if edge.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="無權操作該關係")

    def _ensure_snapshot_access(self, snapshot: Optional[CharacterStateSnapshot], user_id: int) -> None:
        if not snapshot:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="快照不存在")
        if snapshot.user_id != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="無權操作該快照")

    async def _ensure_chapter_belongs_to_project(self, chapter_id: int, project_id: str) -> Chapter:
        chapter = await self.session.get(Chapter, chapter_id)
        if not chapter:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="章節不存在")
        if chapter.project_id != project_id:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="章節不屬於指定專案")
        return chapter
