from typing import List

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from ...db.session import get_session
from ...schemas.dramatic import (
    DramaticGraphResponse,
    PlotEdgeCreate,
    PlotImportRequest,
    PlotGraphResponse,
    PlotNodeCreate,
    RelationImportRequest,
    RelationEdgeCreate,
    StorylineListResponse,
    StorylineMapCreate,
)
from ...services.dramatic_graph_service import DramaticGraphService
from ...services.plot_structure_service import PlotStructureService
from ...services.relationship_extraction_service import RelationshipExtractionService
from ...services.novel_service import NovelService
from ...schemas.user import UserInDB
from ...core.dependencies import get_current_user

router = APIRouter(prefix="/api", tags=["Dramatic & Plot"])


def get_service(session: AsyncSession = Depends(get_session)) -> DramaticGraphService:
    return DramaticGraphService(session)


def get_relation_writer(session: AsyncSession = Depends(get_session)) -> RelationshipExtractionService:
    return RelationshipExtractionService(session)


def get_plot_writer(session: AsyncSession = Depends(get_session)) -> PlotStructureService:
    return PlotStructureService(session)


@router.get("/relations/graph", response_model=DramaticGraphResponse)
async def get_relations(
    project_id: str = Query(..., description="專案 ID"),
    chapter_id: int | None = Query(None, description="章節 ID"),
    service: DramaticGraphService = Depends(get_service),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    await NovelService(session).ensure_project_owner(project_id, current_user.id)
    return await service.get_relations(project_id, chapter_id)


@router.post("/relations/import", response_model=DramaticGraphResponse)
async def import_relations(
    payload: RelationImportRequest,
    writer: RelationshipExtractionService = Depends(get_relation_writer),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    if not payload.relations:
        return DramaticGraphResponse(relations=[])
    await NovelService(session).ensure_project_owner(payload.relations[0].project_id, current_user.id)
    relations = await writer.save_relations(payload.relations)
    return DramaticGraphResponse(relations=relations)


@router.get("/plot/graph", response_model=PlotGraphResponse)
async def get_plot_graph(
    project_id: str = Query(..., description="專案 ID"),
    chapter_id: int | None = Query(None, description="章節 ID"),
    service: DramaticGraphService = Depends(get_service),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    await NovelService(session).ensure_project_owner(project_id, current_user.id)
    return await service.get_plot_graph(project_id, chapter_id)


@router.post("/plot/import", response_model=PlotGraphResponse)
async def import_plot_graph(
    payload: PlotImportRequest,
    writer: PlotStructureService = Depends(get_plot_writer),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    project_id = (
        payload.nodes[0].project_id
        if payload.nodes
        else payload.edges[0].project_id
        if payload.edges
        else payload.storylines[0].project_id
        if payload.storylines
        else None
    )
    if project_id:
        await NovelService(session).ensure_project_owner(project_id, current_user.id)
    nodes_out, edges_out, story_out = await writer.save_nodes_edges(
        payload.nodes,
        payload.edges,
        payload.storylines,
    )
    return PlotGraphResponse(nodes=nodes_out, edges=edges_out, storylines=story_out)


@router.get("/relations/timeline", response_model=DramaticGraphResponse)
async def get_relations_timeline(
    project_id: str = Query(..., description="專案 ID"),
    service: DramaticGraphService = Depends(get_service),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    await NovelService(session).ensure_project_owner(project_id, current_user.id)
    return await service.get_relations_timeline(project_id)


@router.get("/plot/storylines", response_model=StorylineListResponse)
async def get_storylines(
    project_id: str = Query(..., description="專案 ID"),
    service: DramaticGraphService = Depends(get_service),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    await NovelService(session).ensure_project_owner(project_id, current_user.id)
    graph = await service.get_plot_graph(project_id)
    return StorylineListResponse(storylines=graph.storylines)
