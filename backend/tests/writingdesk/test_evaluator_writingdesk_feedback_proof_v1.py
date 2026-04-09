from __future__ import annotations

import hashlib
import json

import pytest
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.novel import Chapter, ChapterEvaluation, NovelProject
from app.models.user import User
from app.services.novel_service import NovelService
from app.services.prompt_engine.e2e_full_loop_v1 import run_full_loop
from app.services.writingdesk.consume_snapshot_api_v1 import get_consumed_snapshot
from app.services.writingdesk.snapshot_viewmodel_v1 import build_snapshot_viewmodel


def _stable_json(value) -> str:
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), default=str)


async def _create_user(session: AsyncSession, username: str = "feedback-proof-user") -> User:
    user = User(username=username, hashed_password="pwd")
    session.add(user)
    await session.flush()
    return user


async def _create_project(session: AsyncSession, user_id: int, project_id: str = "feedback-proof-proj") -> NovelProject:
    project = NovelProject(id=project_id, user_id=user_id, title="Feedback Proof", initial_prompt="")
    session.add(project)
    await session.flush()
    return project


async def _create_chapter(session: AsyncSession, project_id: str, chapter_number: int = 1) -> Chapter:
    chapter = Chapter(project_id=project_id, chapter_number=chapter_number, status="draft")
    session.add(chapter)
    await session.flush()
    return chapter


def test_prompt_engine_snapshot_is_the_canonical_writingdesk_feedback_surface() -> None:
    snapshot = run_full_loop(
        payload_v3={
            "template_context": {"title": "Chapter 1"},
            "orchestrator_context": {"chapter_id": 1},
            "evaluator_context": {
                "score": 0.82,
                "summary": "pace stable",
                "revision_suggestions": ["tighten opening", "fix pacing"],
                "evaluator_hints": ["clarify motive"],
            },
        }
    )

    consumed = get_consumed_snapshot(snapshot=snapshot)
    viewmodel = build_snapshot_viewmodel(snapshot=snapshot)

    assert snapshot["task_id"] == "NS-PE-911-E2E-FullLoop-v1"
    assert consumed["ok"] is True
    assert consumed["snapshot_id"] == snapshot["snapshot_id"]
    assert consumed["snapshot_sha256"] == snapshot["snapshot_sha256"]
    assert consumed["evaluation_preview"] == snapshot["payload_v3"]["evaluator_context"]
    assert snapshot["rendered"]["evaluation_preview"] == snapshot["payload_v3"]["evaluator_context"]
    assert snapshot["meta"]["evaluation_source"] == "payload_v3.evaluator_context"
    expected_hash = hashlib.sha256(_stable_json(snapshot["rendered"]["evaluation_preview"]).encode("utf-8")).hexdigest()
    assert snapshot["meta"]["evaluation_hash"] == expected_hash
    assert snapshot["next_gen_seed"] == {
        "enabled": False,
        "source": "evaluation_preview",
        "revision_ref": None,
        "intent": None,
        "seed_payload_ref": None,
    }
    assert viewmodel["revision"]["primary_sink"] == "revision_checklist"
    assert viewmodel["revision"]["checklist"] == [
        "tighten opening",
        "fix pacing",
        "clarify motive",
    ]
    assert "tighten opening" in viewmodel["revision"]["prompt"]
    assert "clarify motive" in viewmodel["revision"]["publish_revision_bundle"]
    assert viewmodel["revision"]["meta"] == {
        "snapshot_id": snapshot["snapshot_id"],
        "evaluation_hash": expected_hash,
        "next_gen_candidate": False,
    }
    assert viewmodel["next_gen_seed"] == {
        "present": True,
        "enabled": False,
        "consumed": False,
    }


@pytest.mark.asyncio
async def test_chapter_evaluation_persistence_is_a_secondary_surface(db_session: AsyncSession) -> None:
    user = await _create_user(db_session)
    project = await _create_project(db_session, user.id)
    chapter = await _create_chapter(db_session, project.id)
    service = NovelService(db_session)

    await service.add_chapter_evaluation(
        chapter,
        None,
        feedback="score:0.82|summary:pace stable",
        decision="revise",
    )

    rows = await service.list_recent_evaluations(project.id, user.id, chapter_id=chapter.id, limit=1)
    evaluation = (
        await db_session.execute(select(ChapterEvaluation).where(ChapterEvaluation.chapter_id == chapter.id))
    ).scalars().one()

    assert rows[0]["feedback"] == "score:0.82|summary:pace stable"
    assert rows[0]["decision"] == "revise"
    assert "snapshot_id" not in rows[0]
    assert "snapshot_sha256" not in rows[0]
    assert "generation_result" not in rows[0]
    assert "evaluation_preview" not in rows[0]
    assert evaluation.feedback == "score:0.82|summary:pace stable"
    assert evaluation.decision == "revise"
    assert not hasattr(evaluation, "snapshot_id")
    assert not hasattr(evaluation, "snapshot_sha256")
