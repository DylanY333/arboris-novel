from __future__ import annotations

import pytest

from app.models import NovelProject, User
from app.schemas.dramatic import (
    PlotEdgeCreate,
    PlotNodeCreate,
    RelationEdgeCreate,
    StorylineMapCreate,
)
from app.services.plot_structure_service import PlotStructureService
from app.services.relationship_extraction_service import RelationshipExtractionService


@pytest.mark.asyncio
async def test_save_relations(db_session):
    user = User(username="dramatic-user", hashed_password="hashed")
    project = NovelProject(id="proj-dramatic", title="Drama Project", status="draft")
    project.owner = user
    db_session.add_all([user, project])
    await db_session.commit()

    service = RelationshipExtractionService(db_session)
    payloads = [
        RelationEdgeCreate(
            project_id=project.id,
            chapter_id=None,
            source_name="Alice",
            target_name="Bob",
            relation_type="emotion",
            intensity=4,
            summary="盟友",
            metadata={"hint": "trust"},
        )
    ]
    saved = await service.save_relations(payloads)
    assert len(saved) == 1
    assert saved[0].source_name == "Alice"
    assert saved[0].relation_type == "emotion"
    assert saved[0].intensity == 4


@pytest.mark.asyncio
async def test_save_plot_graph(db_session):
    user = User(username="plot-user", hashed_password="hashed")
    project = NovelProject(id="proj-plot", title="Plot Project", status="draft")
    project.owner = user
    db_session.add_all([user, project])
    await db_session.commit()

    service = PlotStructureService(db_session)
    nodes_payload = [
        PlotNodeCreate(
            project_id=project.id,
            title="事件 A",
            summary="起始事件",
            node_type="event",
            sequence_label="S1",
            storyline="A",
            time_marker="T1",
        ),
        PlotNodeCreate(
            project_id=project.id,
            title="事件 B",
            summary="後續事件",
            node_type="event",
            sequence_label="S2",
            storyline="A",
            time_marker="T2",
        ),
    ]
    nodes_created, _, _ = await service.save_nodes_edges(nodes_payload, [], [])
    assert len(nodes_created) == 2

    edges_payload = [
        PlotEdgeCreate(
            project_id=project.id,
            src_id=nodes_created[0].id,
            dst_id=nodes_created[1].id,
            rel="causes",
            weight=1.2,
            note="事件 A 導致事件 B",
            metadata={"importance": "high"},
        )
    ]
    story_payload = [
        StorylineMapCreate(
            project_id=project.id,
            chapter_id=None,
            storyline="A",
            summary="主線敘事",
        )
    ]
    _, edges_created, story_created = await service.save_nodes_edges([], edges_payload, story_payload)
    assert len(edges_created) == 1
    assert edges_created[0].rel == "causes"
    assert len(story_created) == 1
    assert story_created[0].storyline == "A"
