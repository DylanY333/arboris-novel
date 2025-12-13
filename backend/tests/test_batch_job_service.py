from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from app.models.user import User
from sqlalchemy import select

from app.models.batch_job import BatchJobItem
from app.services.batch_job_service import BatchJobService


@pytest.mark.asyncio
async def test_material_batch_job_processing(tmp_path, db_session):
    user = User(username="batch_material", hashed_password="hashed", is_admin=True)
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    service = BatchJobService(db_session)
    job = await service.create_job(user_id=user.id, job_type="material", target_options={"status": "draft"})

    sample_file = tmp_path / "sample.txt"
    sample_file.write_text("這是一段測試素材內容。")
    await service.add_item_from_path(job, sample_file)

    await service.process_job(job.id)
    updated = await service.get_job(job.id)
    assert updated.status == "completed"
    assert updated.success_count == 1
    result = await db_session.execute(select(BatchJobItem).where(BatchJobItem.job_id == job.id))
    items = result.scalars().all()
    assert items[0].status == "completed"
    assert items[0].result_reference is not None


@pytest.mark.asyncio
async def test_novel_batch_job_handles_failures(tmp_path, db_session, monkeypatch):
    user = User(username="batch_novel", hashed_password="hashed", is_admin=True)
    db_session.add(user)
    await db_session.commit()
    await db_session.refresh(user)

    service = BatchJobService(db_session)
    job = await service.create_job(user_id=user.id, job_type="novel", target_options={})

    file_a = tmp_path / "a.txt"
    file_a.write_text("第一份內容")
    file_b = tmp_path / "b.txt"
    file_b.write_text("第二份內容")

    await service.add_item_from_path(job, file_a)
    await service.add_item_from_path(job, file_b)

    processed = []

    async def fake_novel_handler(self, job_obj, item_obj):
        processed.append(item_obj.sequence_no)
        if item_obj.sequence_no == 2:
            raise RuntimeError("boom")
        item_obj.result_reference = "novel_import:1"

    monkeypatch.setattr(BatchJobService, "_handle_novel_item", fake_novel_handler, raising=False)

    await service.process_job(job.id)
    updated = await service.get_job(job.id)

    assert processed == [1, 2]
    assert updated.fail_count == 1
    result = await db_session.execute(select(BatchJobItem).where(BatchJobItem.job_id == job.id).order_by(BatchJobItem.sequence_no))
    statuses = [item.status for item in result.scalars().all()]
    assert statuses == ["completed", "failed"]
    assert updated.status == "completed"
