from __future__ import annotations

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.batch_job import BatchJobCreate, BatchJobDetail, BatchJobRead
from ...schemas.user import UserInDB
from ...services.batch_job_service import BatchJobService
from ...services.batch_job_manager import batch_job_manager


router = APIRouter(prefix="/api/batch-jobs", tags=["Batch Jobs"])


@router.post("", response_model=BatchJobRead, status_code=status.HTTP_201_CREATED)
async def create_batch_job(
    payload: BatchJobCreate,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    service = BatchJobService(session)
    job = await service.create_job(user_id=current_user.id, job_type=payload.job_type, target_options=payload.target_options)
    return job


@router.get("", response_model=list[BatchJobRead])
async def list_batch_jobs(
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    service = BatchJobService(session)
    return await service.list_jobs(current_user.id)


@router.get("/{job_id}", response_model=BatchJobDetail)
async def batch_job_detail(
    job_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    service = BatchJobService(session)
    job = await service.get_job(job_id)
    if not job or job.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="批次任務不存在")
    return BatchJobDetail.model_validate(job, from_attributes=True)


@router.post("/{job_id}/items", response_model=BatchJobDetail)
async def add_batch_item(
    job_id: int,
    file: UploadFile = File(...),
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    service = BatchJobService(session)
    job = await service.get_job(job_id)
    if not job or job.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="批次任務不存在")
    if job.status == "canceled":
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="已取消的任務無法新增項目")
    await service.add_item_from_upload(job, file)
    await batch_job_manager.enqueue(job.id)
    return BatchJobDetail.model_validate(job, from_attributes=True)


@router.post("/{job_id}/cancel", response_model=BatchJobRead)
async def cancel_batch_job(
    job_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
):
    service = BatchJobService(session)
    job = await service.get_job(job_id)
    if not job or job.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="批次任務不存在")
    return await service.cancel_job(job)
