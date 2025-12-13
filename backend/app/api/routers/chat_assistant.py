from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.chat_assistant import ChatAssistantCommand, ChatAssistantResponse
from ...schemas.user import UserInDB
from ...services.chat_assistant_service import ChatAssistantService

router = APIRouter(prefix="/api/chat", tags=["Chat Assistant"])


def get_service(session: AsyncSession = Depends(get_session)) -> ChatAssistantService:
    return ChatAssistantService(session)


@router.post("/execute", response_model=ChatAssistantResponse)
async def execute_command(
    payload: ChatAssistantCommand,
    service: ChatAssistantService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> ChatAssistantResponse:
    return await service.execute(current_user.id, payload)
