from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from ...core.dependencies import get_current_user
from ...schemas.character import CharacterContext, CharacterProfile
from ...schemas.character_patch import CharacterProfilePatch
from ...schemas.user import UserInDB
from ...services.character_service import CharacterService, get_character_service

router = APIRouter(prefix="/api/characters", tags=["characters"])


@router.patch("/{character_id}/patch", response_model=CharacterProfile)
async def patch_character_profile(
    character_id: str,
    patch: CharacterProfilePatch,
    service: CharacterService = Depends(get_character_service),
    current_user: UserInDB = Depends(get_current_user),
) -> CharacterProfile:
    """Apply a partial profile patch to the specified character."""
    profile = service.apply_patch(character_id, patch)
    if profile is None:
        raise HTTPException(status_code=404, detail="Character not found")
    return profile


@router.get("/{character_id}/context", response_model=CharacterContext)
async def get_character_context(
    character_id: str,
    service: CharacterService = Depends(get_character_service),
    current_user: UserInDB = Depends(get_current_user),
) -> CharacterContext:
    """取得角色的寫作上下文摘要。"""
    ctx = service.build_context(character_id)
    if ctx is None:
        raise HTTPException(status_code=404, detail="Character not found")
    return ctx
