from __future__ import annotations

from typing import Iterable, Optional, Sequence

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.creative import CreativeEdge, CreativeNode, IdeaEvaluationRecord


class CreativeRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_node(
        self,
        *,
        project_id: str,
        name: str,
        type: str,
        summary: Optional[str],
        payload_json: Optional[dict],
        parent_id: Optional[int] = None,
        version: Optional[int] = None,
    ) -> CreativeNode:
        node = CreativeNode(
            project_id=project_id,
            name=name,
            type=type,
            summary=summary,
            payload_json=payload_json,
            parent_id=parent_id,
            version=version or 1,
        )
        self.session.add(node)
        await self.session.flush()
        return node

    async def get_node(self, node_id: int) -> Optional[CreativeNode]:
        result = await self.session.execute(select(CreativeNode).where(CreativeNode.id == node_id))
        return result.scalar_one_or_none()

    async def list_nodes(
        self,
        project_id: str,
        *,
        node_types: Optional[Sequence[str]] = None,
        limit: int = 50,
        offset: int = 0,
    ) -> list[CreativeNode]:
        stmt = select(CreativeNode).where(CreativeNode.project_id == project_id)
        if node_types:
            stmt = stmt.where(CreativeNode.type.in_(node_types))
        stmt = stmt.order_by(CreativeNode.updated_at.desc()).offset(offset)
        if limit:
            stmt = stmt.limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create_edges_bulk(
        self,
        edges: Sequence[dict],
    ) -> None:
        for edge in edges:
            record = CreativeEdge(**edge)
        self.session.add(record)
        await self.session.flush()

    async def list_edges(self, project_id: str, rel: Optional[str] = None) -> list[CreativeEdge]:
        stmt = select(CreativeEdge).where(CreativeEdge.project_id == project_id).order_by(desc(CreativeEdge.created_at))
        if rel:
            stmt = stmt.where(CreativeEdge.rel == rel)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def create_edge(
        self,
        *,
        project_id: str,
        src_id: int,
        dst_id: int,
        rel: str,
        weight: Optional[float] = None,
        note: Optional[str] = None,
    ) -> CreativeEdge:
        edge = CreativeEdge(
            project_id=project_id,
            src_id=src_id,
            dst_id=dst_id,
            rel=rel,
            weight=weight,
            note=note,
        )
        self.session.add(edge)
        await self.session.flush()
        return edge

    async def create_evaluation(
        self,
        *,
        project_id: str,
        node_id: Optional[int],
        novelty: float,
        consistency: float,
        coherence: float,
        usability: float,
        comments: Optional[list[str]],
        decided_by_council: bool,
    ) -> IdeaEvaluationRecord:
        record = IdeaEvaluationRecord(
            project_id=project_id,
            node_id=node_id,
            novelty=novelty,
            consistency=consistency,
            coherence=coherence,
            usability=usability,
            comments={"items": comments or []},
            decided_by_council=decided_by_council,
        )
        self.session.add(record)
        await self.session.flush()
        return record

    async def list_evaluations(
        self,
        project_id: str,
        *,
        limit: int = 50,
        offset: int = 0,
    ) -> list[IdeaEvaluationRecord]:
        stmt = (
            select(IdeaEvaluationRecord)
            .where(IdeaEvaluationRecord.project_id == project_id)
            .order_by(desc(IdeaEvaluationRecord.created_at))
            .offset(offset)
        )
        if limit:
            stmt = stmt.limit(limit)
        result = await self.session.execute(stmt)
        return list(result.scalars().all())
