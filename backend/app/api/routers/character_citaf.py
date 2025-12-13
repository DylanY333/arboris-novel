from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from ...core.dependencies import get_current_user
from ...schemas.character_patch import CharacterAnalysisResult
from ...schemas.user import UserInDB
from ...services.citaf_analyzer_service import get_citaf_analyzer_service

router = APIRouter(prefix="/api/characters", tags=["characters"])


class CharacterAnalyzeRequest(BaseModel):
    character_name: Optional[str] = None
    raw_text: str


@router.post("/analyze", response_model=CharacterAnalysisResult)
async def analyze_character(
    payload: CharacterAnalyzeRequest,
    current_user: UserInDB = Depends(get_current_user),
) -> CharacterAnalysisResult:
    service = get_citaf_analyzer_service()
    return service.analyze(character_name=payload.character_name, raw_text=payload.raw_text)
