from __future__ import annotations

from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException

from ...core.dependencies import get_current_user
from ...schemas.character_profile import CharacterProfile, CharacterProfileCreate, CharacterProfileUpdate
from ...schemas.user import UserInDB
from ...services.character_service import CharacterService, get_character_service

router = APIRouter(prefix="/api/character", tags=["Character"])


@router.get("", response_model=List[CharacterProfile])
async def list_characters(
    project_id: Optional[str] = None,
    novel_id: Optional[str] = None,
    service: CharacterService = Depends(get_character_service),
    current_user: UserInDB = Depends(get_current_user),
) -> List[CharacterProfile]:
    return service.list_characters(project_id=project_id, novel_id=novel_id)


@router.get("/{character_id}", response_model=CharacterProfile)
async def get_character(
    character_id: str,
    service: CharacterService = Depends(get_character_service),
    current_user: UserInDB = Depends(get_current_user),
) -> CharacterProfile:
    profile = service.get_character(character_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Character not found")
    return profile


@router.post("", response_model=CharacterProfile)
async def create_character(
    payload: CharacterProfileCreate,
    service: CharacterService = Depends(get_character_service),
    current_user: UserInDB = Depends(get_current_user),
) -> CharacterProfile:
    return service.create_character(payload)


@router.put("/{character_id}", response_model=CharacterProfile)
async def update_character(
    character_id: str,
    payload: CharacterProfileUpdate,
    service: CharacterService = Depends(get_character_service),
    current_user: UserInDB = Depends(get_current_user),
) -> CharacterProfile:
    updated = service.update_character(character_id, payload)
    if updated is None:
        raise HTTPException(status_code=404, detail="Character not found")
    return updated


@router.delete("/{character_id}")
async def delete_character(
    character_id: str,
    service: CharacterService = Depends(get_character_service),
    current_user: UserInDB = Depends(get_current_user),
) -> dict:
    success = service.delete_character(character_id)
    if not success:
        raise HTTPException(status_code=404, detail="Character not found")
    return {"status": "deleted", "id": character_id}
