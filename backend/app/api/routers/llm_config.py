import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.llm_config import LLMConfigCreate, LLMConfigRead
from ...schemas.user import UserInDB
from ...services.llm_config_service import LLMConfigService
from ...services.llm_service import LLMService


logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/llm-config", tags=["LLM Configuration"])


def get_llm_config_service(session: AsyncSession = Depends(get_session)) -> LLMConfigService:
    return LLMConfigService(session)


@router.get("", response_model=LLMConfigRead)
async def read_llm_config(
    service: LLMConfigService = Depends(get_llm_config_service),
    current_user: UserInDB = Depends(get_current_user),
) -> LLMConfigRead:
    config = await service.get_config(current_user.id)
    if config:
        logger.info("用户 %s 获取 LLM 配置", current_user.id)
        return config

    logger.info("用户 %s 尚未设置 LLM 配置，返回可编辑空态", current_user.id)
    return LLMConfigRead(
        user_id=current_user.id,
        llm_provider_url=None,
        llm_provider_api_key=None,
        llm_provider_model=None,
        embedding_provider=None,
        embedding_base_url=None,
        embedding_api_key=None,
        embedding_model=None,
        rerank_provider=None,
        rerank_model=None,
        council_config=None,
        flow_overrides=None,
    )


@router.put("", response_model=LLMConfigRead)
async def upsert_llm_config(
    payload: LLMConfigCreate,
    service: LLMConfigService = Depends(get_llm_config_service),
    current_user: UserInDB = Depends(get_current_user),
) -> LLMConfigRead:
    logger.info("用户 %s 更新 LLM 配置", current_user.id)
    return await service.upsert_config(current_user.id, payload)


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
async def delete_llm_config(
    service: LLMConfigService = Depends(get_llm_config_service),
    current_user: UserInDB = Depends(get_current_user),
) -> None:
    deleted = await service.delete_config(current_user.id)
    if not deleted:
        logger.warning("用户 %s 删除 LLM 配置失败，未找到记录", current_user.id)
        raise HTTPException(status_code=404, detail="未找到配置")
    logger.info("用户 %s 删除 LLM 配置", current_user.id)


@router.post("/test")
async def test_llm_connection(
    payload: Optional[LLMConfigCreate] = None,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> dict:
    llm_service = LLMService(session)
    override = payload.model_dump(exclude_unset=True) if payload else None
    result = await llm_service.test_llm_connection(current_user.id, override=override)
    logger.info("用户 %s 测试 LLM 连接成功，模型=%s", current_user.id, result.get("model"))
    return result


@router.post("/test-embedding")
async def test_embedding_connection(
    payload: Optional[LLMConfigCreate] = None,
    session: AsyncSession = Depends(get_session),
    current_user: UserInDB = Depends(get_current_user),
) -> dict:
    llm_service = LLMService(session)
    override = payload.model_dump(exclude_unset=True) if payload else None
    result = await llm_service.test_embedding_connection(current_user.id, override=override)
    logger.info(
        "用户 %s 测试嵌入模型连接成功，提供方=%s 模型=%s",
        current_user.id,
        result.get("provider"),
        result.get("model"),
    )
    return result
