from __future__ import annotations

from uuid import uuid4

import pytest

from app.models.novel import NovelProject
from app.models.user import User
from app.schemas.inspiration import (
    CreativeBranchRequest,
    InspirationAdoptRequest,
    InspirationEvaluateRequest,
    InspirationGenerateRequest,
)
from app.services.creative_service import CreativeService
from app.services.inspiration_service import InspirationService


async def _create_project(session):
    user = User(username=f"inspiration_user_{uuid4().hex[:6]}", hashed_password="hashed", is_admin=False)
    session.add(user)
    await session.flush()
    project = NovelProject(id=f"proj-inspiration-{user.id}", user_id=user.id, title="Inspiration Demo", initial_prompt="start")
    session.add(project)
    await session.commit()
    await session.refresh(user)
    await session.refresh(project)
    return user, project


@pytest.mark.asyncio
async def test_creative_branch_and_evaluation_log(db_session):
    user, project = await _create_project(db_session)
    inspiration = InspirationService(db_session)
    creative = CreativeService(db_session)

    draft = await inspiration.generate_draft(
        user_id=user.id,
        payload=InspirationGenerateRequest(seed_text="夢境稅局", scope="world"),
    )
    await inspiration.adopt_draft(
        user_id=user.id,
        payload=InspirationAdoptRequest(project_id=project.id, draft=draft),
    )

    nodes = await creative.list_nodes(user.id, project.id, limit=200)
    assert nodes, "Expected adopt_draft to create creative nodes"

    base_node = nodes[0]
    branch = await creative.branch_node(
        user.id,
        CreativeBranchRequest(
            project_id=project.id,
            node_id=base_node.id,
            name=f"{base_node.name} · 分支",
            summary=base_node.summary,
        ),
    )
    assert branch.parent_id == base_node.id
    assert branch.version == base_node.version + 1

    await inspiration.evaluate_idea(
        user.id,
        InspirationEvaluateRequest(
            seed_text="評估靈感",
            scope="world",
            summary="測試評估",
            project_id=project.id,
        ),
    )

    evaluations = await creative.list_evaluations(user.id, project.id, limit=5)
    assert evaluations
    assert evaluations[0].project_id == project.id
