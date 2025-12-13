from __future__ import annotations

from typing import List, Optional, Sequence

from fastapi import HTTPException, status

from ..repositories.creative_repository import CreativeRepository
from ..schemas.inspiration import (
    CreativeBranchRequest,
    CreativeEdgeLinkRequest,
    CreativeEdgeRead,
    CreativeNodeRead,
    IdeaEvaluationRecordRead,
)
from .novel_service import NovelService


class CreativeService:
    """提供 Inspiration Hub 創世圖譜的查詢與編輯。"""

    def __init__(self, session):
        self.session = session
        self.creative_repo = CreativeRepository(session)
        self.novel_service = NovelService(session)
        # CreativeGraph 目前為資料操作，不經 LLM，預留 token_meter_metadata 以便後續拓展
        self.meter_metadata = {"stage": "creative.graph", "flow": "inspiration"}

    async def list_nodes(
        self,
        user_id: int,
        project_id: str,
        *,
        node_types: Optional[Sequence[str]] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> List[CreativeNodeRead]:
        await self.novel_service.ensure_project_owner(project_id, user_id)
        nodes = await self.creative_repo.list_nodes(
            project_id=project_id,
            node_types=node_types,
            limit=limit,
            offset=offset,
        )
        return [CreativeNodeRead.model_validate(node) for node in nodes]

    async def branch_node(self, user_id: int, payload: CreativeBranchRequest) -> CreativeNodeRead:
        await self.novel_service.ensure_project_owner(payload.project_id, user_id)
        base = await self.creative_repo.get_node(payload.node_id)
        if not base or base.project_id != payload.project_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="找不到欲分支的節點")
        cloned = await self.creative_repo.create_node(
            project_id=base.project_id,
            name=payload.name or base.name,
            type=base.type,
            summary=payload.summary if payload.summary is not None else base.summary,
            payload_json=payload.payload_json if payload.payload_json is not None else base.payload_json,
            parent_id=base.id,
            version=base.version + 1,
        )
        await self.session.commit()
        return CreativeNodeRead.model_validate(cloned)

    async def list_edges(
        self,
        user_id: int,
        project_id: str,
        *,
        rel: Optional[str] = None,
    ) -> List[CreativeEdgeRead]:
        await self.novel_service.ensure_project_owner(project_id, user_id)
        edges = await self.creative_repo.list_edges(project_id=project_id, rel=rel)
        return [CreativeEdgeRead.model_validate(edge) for edge in edges]

    async def link_nodes(self, user_id: int, payload: CreativeEdgeLinkRequest) -> CreativeEdgeRead:
        await self.novel_service.ensure_project_owner(payload.project_id, user_id)
        src = await self.creative_repo.get_node(payload.src_id)
        dst = await self.creative_repo.get_node(payload.dst_id)
        if not src or src.project_id != payload.project_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="來源節點不存在或不屬於此專案")
        if not dst or dst.project_id != payload.project_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="目標節點不存在或不屬於此專案")
        edge = await self.creative_repo.create_edge(
            project_id=payload.project_id,
            src_id=payload.src_id,
            dst_id=payload.dst_id,
            rel=payload.rel,
            weight=payload.weight,
            note=payload.note,
        )
        await self.session.commit()
        return CreativeEdgeRead.model_validate(edge)

    async def list_evaluations(
        self,
        user_id: int,
        project_id: str,
        *,
        limit: int = 30,
        offset: int = 0,
    ) -> List[IdeaEvaluationRecordRead]:
        await self.novel_service.ensure_project_owner(project_id, user_id)
        records = await self.creative_repo.list_evaluations(project_id=project_id, limit=limit, offset=offset)
        result: List[IdeaEvaluationRecordRead] = []
        for record in records:
            comments_dict = record.comments or {}
            comments = comments_dict.get("items") if isinstance(comments_dict, dict) else comments_dict
            payload = {
                "id": record.id,
                "project_id": record.project_id,
                "node_id": record.node_id,
                "novelty": float(record.novelty),
                "consistency": float(record.consistency),
                "coherence": float(record.coherence),
                "usability": float(record.usability),
                "comments": comments or [],
                "decided_by_council": record.decided_by_council,
                "created_at": record.created_at,
            }
            result.append(IdeaEvaluationRecordRead(**payload))
        return result
