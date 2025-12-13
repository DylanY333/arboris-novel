from __future__ import annotations

import pytest
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.novel import Chapter, NovelProject
from app.models.user import User
from app.schemas.story_graph import (
    CharacterStateSnapshotCreate,
    StoryGraphEdgeCreate,
    StoryGraphNodeCreate,
)
from app.services.story_graph_service import StoryGraphService


async def _create_user(session: AsyncSession, username: str = "graph-user") -> User:
    user = User(username=username, hashed_password="pwd")
    session.add(user)
    await session.flush()
    return user


async def _create_project(session: AsyncSession, user_id: int, project_id: str = "graph-proj") -> NovelProject:
    project = NovelProject(id=project_id, user_id=user_id, title="Graph Demo", initial_prompt="")
    session.add(project)
    await session.flush()
    return project


async def _create_chapter(session: AsyncSession, project_id: str, chapter_number: int = 1) -> Chapter:
    chapter = Chapter(project_id=project_id, chapter_number=chapter_number, status="draft")
    session.add(chapter)
    await session.flush()
    return chapter


@pytest.mark.asyncio
async def test_create_and_list_nodes(db_session: AsyncSession):
    user = await _create_user(db_session)
    project = await _create_project(db_session, user.id)
    service = StoryGraphService(db_session)

    node = await service.create_node(
        user.id,
        StoryGraphNodeCreate(project_id=project.id, node_type="character", name="主角"),
    )
    assert node.name == "主角"
    assert node.node_type == "character"

    nodes = await service.list_nodes(user.id, project_id=project.id)
    assert len(nodes) == 1
    assert nodes[0].name == "主角"


@pytest.mark.asyncio
async def test_create_edge_and_filter(db_session: AsyncSession):
    user = await _create_user(db_session, username="edge-owner")
    project = await _create_project(db_session, user.id, project_id="edge-proj")
    service = StoryGraphService(db_session)

    protagonist = await service.create_node(
        user.id,
        StoryGraphNodeCreate(project_id=project.id, node_type="character", name="主角"),
    )
    incident = await service.create_node(
        user.id,
        StoryGraphNodeCreate(project_id=project.id, node_type="event", name="事件A"),
    )

    edge = await service.create_edge(
        user.id,
        StoryGraphEdgeCreate(
            project_id=project.id,
            source_node_id=protagonist.id,
            target_node_id=incident.id,
            relation_type="involved_in",
            description="主角參與事件A",
        ),
    )
    assert edge.relation_type == "involved_in"

    edges = await service.list_edges(user.id, project_id=project.id, node_id=protagonist.id)
    assert len(edges) == 1
    assert edges[0].target_node_id == incident.id


@pytest.mark.asyncio
async def test_character_snapshot_requires_character_node(db_session: AsyncSession):
    user = await _create_user(db_session, username="snapshot-owner")
    project = await _create_project(db_session, user.id, project_id="snap-proj")
    chapter = await _create_chapter(db_session, project.id)
    service = StoryGraphService(db_session)

    character_node = await service.create_node(
        user.id,
        StoryGraphNodeCreate(project_id=project.id, node_type="character", name="配角"),
    )
    event_node = await service.create_node(
        user.id,
        StoryGraphNodeCreate(project_id=project.id, node_type="event", name="事件B"),
    )

    snapshot = await service.create_snapshot(
        user.id,
        CharacterStateSnapshotCreate(
            project_id=project.id,
            node_id=character_node.id,
            chapter_id=chapter.id,
            time_marker="第1章",
            summary="狀態良好",
            state={"mood": "穩定"},
        ),
    )
    assert snapshot.node_id == character_node.id
    assert snapshot.time_marker == "第1章"

    with pytest.raises(HTTPException):
        await service.create_snapshot(
            user.id,
            CharacterStateSnapshotCreate(
                project_id=project.id,
                node_id=event_node.id,
                summary="事件狀態",
            ),
        )
