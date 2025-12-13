from __future__ import annotations

from typing import Optional

from fastapi import HTTPException, status

from ..repositories.resource_library_repository import ResourceLibraryRepository
from ..schemas.dramatic import (
    PlotEdgeCreate,
    PlotNodeCreate,
    RelationEdgeCreate,
    StorylineMapCreate,
)
from .relationship_extraction_service import RelationshipExtractionService
from .plot_structure_service import PlotStructureService

class MappingEngine:
    """占位：外部小說拆解 → 本系統 Dramatic/Plot Graph 映射邏輯。"""

    def __init__(
        self,
        session,
        *,
        repo: Optional[ResourceLibraryRepository] = None,
        relation_service: Optional[RelationshipExtractionService] = None,
        plot_service: Optional[PlotStructureService] = None,
    ):
        self.session = session
        self.repo = repo or ResourceLibraryRepository(session)
        self.relation_service = relation_service or RelationshipExtractionService(session)
        self.plot_service = plot_service or PlotStructureService(session)

    async def map_import_to_graphs(self, *, import_id: int, project_id: Optional[str]) -> dict:
        record = await self.repo.get_novel_import(import_id)
        if not record:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="找不到指定的導入記錄")

        target_project = project_id or record.project_id
        if not target_project:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="缺少 project_id 供映射使用")

        payload = record.extraction_result or {}
        relations_raw = payload.get("relationships") or []
        plot_raw = payload.get("plot_points") or []

        relation_creates: list[RelationEdgeCreate] = []
        for item in relations_raw:
            if not isinstance(item, dict):
                continue
            src = item.get("source_name") or item.get("source") or item.get("from")
            dst = item.get("target_name") or item.get("target") or item.get("to")
            if not src or not dst:
                continue
            relation_creates.append(
                RelationEdgeCreate(
                    project_id=target_project,
                    chapter_id=item.get("chapter_id"),
                    source_name=src,
                    target_name=dst,
                    relation_type=item.get("relation_type") or item.get("type") or "relation",
                    intensity=_clamp_int(item.get("intensity", 0)),
                    sentiment=item.get("sentiment"),
                    summary=item.get("summary") or item.get("desc"),
                    metadata={
                        "mapped_from": "novel_import",
                        "import_id": import_id,
                        **(item.get("metadata") or {}),
                    },
                )
            )

        nodes: list[PlotNodeCreate] = []
        edges: list[PlotEdgeCreate] = []
        storylines: list[StorylineMapCreate] = []
        storyline_label = "A"
        for idx, item in enumerate(plot_raw, start=1):
            if not isinstance(item, dict):
                continue
            storyline = item.get("storyline") or storyline_label
            storyline_label = storyline  # keep last seen
            nodes.append(
                PlotNodeCreate(
                    project_id=target_project,
                    chapter_id=item.get("chapter_id"),
                    title=item.get("title") or item.get("event") or f"情節 {idx}",
                    summary=item.get("summary") or item.get("desc"),
                    node_type=item.get("node_type") or "event",
                    sequence_label=item.get("sequence_label") or f"S{idx}",
                    storyline=storyline,
                    time_marker=item.get("time_marker") or f"T{idx}",
                    metadata={
                        "mapped_from": "novel_import",
                        "import_id": import_id,
                        **(item.get("metadata") or {}),
                    },
                )
            )
            if idx > 1:
                edges.append(
                    PlotEdgeCreate(
                        project_id=target_project,
                        src_id=idx - 1,
                        dst_id=idx,
                        rel=item.get("rel") or "follows",
                        weight=float(item.get("weight") or 1.0),
                        note=item.get("note"),
                        metadata={"mapped_from": "novel_import", "import_id": import_id},
                    )
                )
            storylines.append(
                StorylineMapCreate(
                    project_id=target_project,
                    chapter_id=item.get("chapter_id"),
                    storyline=storyline,
                    summary=item.get("story_summary") or item.get("storyline_summary") or item.get("summary"),
                    metadata={"mapped_from": "novel_import", "import_id": import_id},
                )
            )

        saved_relations = await self.relation_service.save_relations(relation_creates) if relation_creates else []
        saved_nodes: list = []
        saved_edges: list = []
        saved_stories: list = []
        if nodes or edges or storylines:
            saved_nodes, saved_edges, saved_stories = await self.plot_service.save_nodes_edges(nodes, edges, storylines)

        return {
            "project_id": target_project,
            "import_id": import_id,
            "relations_written": len(saved_relations),
            "plot_nodes_written": len(saved_nodes),
            "plot_edges_written": len(saved_edges),
            "storylines_written": len(saved_stories),
        }


def _clamp_int(value) -> int:
    try:
        return max(-10, min(10, int(value)))
    except Exception:
        return 0
