from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import uuid4

from ..schemas.character import CharacterContext, CharacterProfile as LegacyCharacterProfile, CharacterProfileList
from ..schemas.character_patch import CharacterProfilePatch
from ..schemas.character_profile import (
    CharacterProfile as CharacterProfileV2,
    CharacterProfileCreate,
    CharacterProfileUpdate,
    CITAFSummary,
)


class CharacterService:
    """Service handling both legacy CharacterProfile v1 and CharacterProfile v2 (CITAF v2)."""

    def __init__(self) -> None:
        self._store: Dict[str, LegacyCharacterProfile] = {}
        self._store_v2: Dict[str, CharacterProfileV2] = {}

    # === Legacy v1 API ===
    def list_profiles(self) -> CharacterProfileList:
        items = list(self._store.values())
        return CharacterProfileList(items=items, total=len(items))

    def get_profile(self, character_id: str) -> Optional[LegacyCharacterProfile]:
        return self._store.get(character_id)

    def create_profile(self, profile: LegacyCharacterProfile) -> LegacyCharacterProfile:
        profile.created_at = profile.created_at or datetime.utcnow()
        profile.updated_at = profile.updated_at or profile.created_at
        self._store[profile.id] = profile
        return profile

    def update_profile(self, character_id: str, profile: LegacyCharacterProfile) -> Optional[LegacyCharacterProfile]:
        if character_id not in self._store:
            return None
        profile.updated_at = datetime.utcnow()
        self._store[character_id] = profile
        return profile

    def delete_profile(self, character_id: str) -> bool:
        return self._store.pop(character_id, None) is not None

    def apply_patch(self, character_id: str, patch: CharacterProfilePatch) -> Optional[LegacyCharacterProfile]:
        profile = self.get_profile(character_id)
        if profile is None:
            return None

        if not patch.is_empty():
            self._apply_patch_fields(profile, patch)

        profile.updated_at = datetime.utcnow()
        self._store[character_id] = profile
        return profile

    @staticmethod
    def _apply_patch_fields(profile: LegacyCharacterProfile, patch: CharacterProfilePatch) -> None:
        if patch.identity_core is not None:
            profile.identity_core = patch.identity_core
        if patch.psychology is not None:
            profile.psychology = patch.psychology
        if patch.voice is not None:
            profile.voice = patch.voice
        if patch.tags is not None:
            profile.tags = patch.tags
        if hasattr(profile, "citaf") and patch.citaf is not None:
            profile.citaf = patch.citaf

    def build_context(self, character_id: str) -> Optional[CharacterContext]:
        profile = self.get_profile(character_id)
        if profile is None:
            return None

        def _format(value: Any) -> str:
            if not value:
                return ""
            if isinstance(value, str):
                return value
            try:
                return json.dumps(value, ensure_ascii=False, indent=2)
            except TypeError:
                return str(value)

        identity_summary = _format(profile.identity_core)
        psychology_summary = _format(profile.psychology)
        voice_summary = _format(profile.voice)
        tags_summary = ", ".join(profile.tags) if profile.tags else "（未設定）"

        sections: Dict[str, str] = {}
        if identity_summary:
            sections["identity"] = identity_summary
        if psychology_summary:
            sections["psychology"] = psychology_summary
        if voice_summary:
            sections["voice"] = voice_summary
        if profile.tags:
            sections["tags"] = tags_summary

        name = ""
        if isinstance(profile.identity_core, dict):
            raw_name = profile.identity_core.get("name")
            if isinstance(raw_name, str):
                name = raw_name
        title_name = name or character_id

        context_text = "\n".join(
            [
                f"角色名稱：{title_name}",
                "基本設定：",
                identity_summary or "（未設定）",
                "",
                "性格與動機：",
                psychology_summary or "（未設定）",
                "",
                "語氣與說話風格：",
                voice_summary or "（未設定）",
                "",
                "TAG 標籤：",
                tags_summary or "（未設定）",
            ]
        )

        return CharacterContext(character_id=character_id, context_text=context_text, sections=sections or None)

    # === Character Profile v2 ===
    def list_characters(self, project_id: Optional[str] = None, novel_id: Optional[str] = None) -> List[CharacterProfileV2]:
        results: List[CharacterProfileV2] = list(self._store_v2.values())
        if project_id is not None:
            results = [item for item in results if item.project_id == project_id]
        if novel_id is not None:
            results = [item for item in results if item.novel_id == novel_id]
        return results

    def get_character(self, character_id: str) -> Optional[CharacterProfileV2]:
        return self._store_v2.get(character_id)

    def create_character(self, profile: CharacterProfileCreate | CharacterProfileV2) -> CharacterProfileV2:
        payload = profile.model_dump()
        character_id = payload.get("id") or str(uuid4())
        now = datetime.utcnow()
        payload["id"] = character_id
        payload["created_at"] = payload.get("created_at") or now
        payload["updated_at"] = payload.get("updated_at") or payload["created_at"]
        record = CharacterProfileV2(**payload)
        self._store_v2[character_id] = record
        return record

    def update_character(self, character_id: str, profile: CharacterProfileUpdate | CharacterProfileV2) -> Optional[CharacterProfileV2]:
        existing = self._store_v2.get(character_id)
        if existing is None:
            return None

        if isinstance(profile, CharacterProfileV2):
            updated_dict = profile.model_dump()
        else:
            patch_data = profile.model_dump(exclude_unset=True)
            updated_dict = existing.model_dump()
            updated_dict.update(patch_data)

        updated_dict["id"] = character_id
        updated_dict["updated_at"] = datetime.utcnow()
        updated = CharacterProfileV2(**updated_dict)
        self._store_v2[character_id] = updated
        return updated

    def delete_character(self, character_id: str) -> bool:
        return self._store_v2.pop(character_id, None) is not None

    @staticmethod
    def character_profile_to_context(profile: CharacterProfileV2) -> Dict[str, Any]:
        summary: Optional[CITAFSummary] = profile.citaf.summary if profile.citaf else None
        return {
            "id": profile.id,
            "name": profile.name,
            "zh_name": profile.zh_name,
            "role": profile.role,
            "archetype": profile.archetype,
            "core_conflict": summary.core_conflict if summary else None,
            "fatal_flaw": summary.fatal_flaw if summary else None,
            "growth_arc_hint": summary.growth_arc_hint if summary else None,
        }


_shared_character_service: Optional[CharacterService] = None


def get_character_service() -> CharacterService:
    global _shared_character_service
    if _shared_character_service is None:
        _shared_character_service = CharacterService()
    return _shared_character_service
