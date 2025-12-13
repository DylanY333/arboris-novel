from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ...core.dependencies import get_current_user
from ...db.session import get_session
from ...schemas.user import UserInDB
from ...schemas.voice import VoiceIntent, VoiceIntentRequest
from ...services.voice_intent_service import VoiceIntentService

router = APIRouter(prefix="/api/voice", tags=["Voice"])


def get_service(session: AsyncSession = Depends(get_session)) -> VoiceIntentService:
    return VoiceIntentService(session)


@router.post("/intent", response_model=VoiceIntent)
async def parse_voice_intent(
    payload: VoiceIntentRequest,
    service: VoiceIntentService = Depends(get_service),
    current_user: UserInDB = Depends(get_current_user),
) -> VoiceIntent:
    return await service.parse_intent(current_user.id, payload)
