from __future__ import annotations

from typing import Any, Dict, Iterable, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import WorldbookEntity
from ..repositories.worldbook_repository import WorldbookRepository
from ..schemas.worldbook import (
    WorldbookCharacterEntity,
    WorldbookCharacterWithProfile,
    WorldbookEntityCreate,
    WorldbookEntityUpdate,
)
from .character_service import CharacterService, get_character_service


class WorldbookService:
    """世界書 CRUD 與上下文導出。"""

    def __init__(self, session: AsyncSession):
        self.repo = WorldbookRepository(session)
        self.session = session
        self.character_service: CharacterService = get_character_service()

    async def create(self, payload: WorldbookEntityCreate) -> WorldbookEntity:
        payload_dict = payload.model_dump()
        if payload.entity_type == "character":
            payload_dict = self._sanitize_character_payload(payload_dict)
        instance = WorldbookEntity(**payload_dict)
        return await self.repo.add(instance)

    async def update(self, entity_id: int, payload: WorldbookEntityUpdate) -> Optional[WorldbookEntity]:
        existing = await self.repo.get(id=entity_id)
        if not existing:
            return None
        update_payload = payload.model_dump(exclude_unset=True)
        if existing.entity_type == "character":
            update_payload = self._sanitize_character_payload(update_payload)
        await self.repo.update_fields(existing, **update_payload)
        return existing

    async def list(self, project_id: Optional[str] = None) -> Iterable[WorldbookEntity]:
        return await self.repo.list_by_project(project_id)

    async def get(self, entity_id: int) -> Optional[WorldbookEntity]:
        return await self.repo.get(id=entity_id)

    async def get_character_with_profile(
        self, entity_id: int, include_profile: bool = False
    ) -> Optional[WorldbookCharacterWithProfile]:
        entity = await self.repo.get(id=entity_id)
        if not entity or entity.entity_type != "character":
            return None

        character = self._build_character_entity(entity)
        profile = (
            self.character_service.get_profile(character.profile_ref) if include_profile and character.profile_ref else None
        )

        return WorldbookCharacterWithProfile(character=character, profile=profile)

    async def delete(self, entity_id: int) -> bool:
        existing = await self.repo.get(id=entity_id)
        if not existing:
            return False
        await self.repo.delete_entity(existing)
        return True

    async def get_context(
        self, project_id: Optional[str], novel_id: Optional[str] = None, chapter_id: Optional[str] = None
    ) -> dict:
        # TODO: 接 DB 真實資料，目前回傳假資料
        return {
            "world_entities": [
                {"id": "w1", "type": "world", "name": "浮云山界", "summary": "灵气充沛的山脉", "tags": ["山脉", "修仙"]},
            ],
            "characters": [
                {"id": "c1", "type": "character", "name": "李青云", "summary": "剑修弟子", "tags": ["剑修", "主角"]},
                {"id": "c2", "type": "character", "name": "苏婉儿", "summary": "丹修师妹", "tags": ["丹修", "师妹"]},
            ],
            "items": [
                {"id": "i1", "type": "item", "name": "灵玉佩", "summary": "内藏阵法的玉佩", "tags": ["法器"]},
            ],
            "events": [
                {"id": "e1", "type": "event", "name": "宗门试炼", "summary": "新弟子入门考核", "tags": ["试炼", "宗门"]},
            ],
            "novel_memory": {
                "character_states": {"李青云": "突破前夕", "苏婉儿": "准备炼丹"},
                "open_loops": ["找回失踪师兄", "解锁玉佩阵法"],
                "resolved_loops": [],
                "notes": "当前章节侧重宗门内部冲突",
            },
        }

    async def get_entity_context_details(self, entity: WorldbookEntity) -> Dict[str, Any]:
        return {
            "recent_notes": self._extract_recent_notes(entity),
            "related_rag_snippets": [],
            "retrieval_provenance": {
                "strategy": "unavailable",
                "worldbook_filters_applied": False,
                "worldbook_hints_applied": False,
                "fallback_used": False,
                "snippet_count": 0,
            },
        }

    @staticmethod
    def _extract_recent_notes(entity: WorldbookEntity) -> list[str]:
        data = entity.data if isinstance(entity.data, dict) else {}
        world_meta = data.get("world_meta") or data.get("worldMeta") or {}
        notes: list[str] = []

        def _append_note(value: Any) -> None:
            if isinstance(value, str):
                cleaned = value.strip()
                if cleaned and cleaned not in notes:
                    notes.append(cleaned)
            elif isinstance(value, list):
                for item in value:
                    _append_note(item)

        _append_note(data.get("notes"))
        _append_note(data.get("note"))
        if isinstance(world_meta, dict):
            _append_note(world_meta.get("notes"))
        _append_note(data.get("rumors"))
        return notes[:5]

    @staticmethod
    def _sanitize_character_payload(payload_dict: Dict[str, Any]) -> Dict[str, Any]:
        """Remove psychology/voice/growth payloads for character nodes to keep CharacterProfile as the source of truth."""
        if "data" not in payload_dict:
            return payload_dict

        data = payload_dict.get("data") or {}
        if payload_dict.get("data") is None:
            payload_dict["data"] = None
            return payload_dict
        if not isinstance(data, dict):
            data = {}

        forbidden_keys = {"psychology", "voice", "citaf", "growth", "personality", "inner_conflict"}
        cleaned_data = {key: value for key, value in data.items() if key not in forbidden_keys}

        payload_dict["data"] = cleaned_data
        return payload_dict

    @staticmethod
    def _build_character_entity(entity: WorldbookEntity) -> WorldbookCharacterEntity:
        data = entity.data if isinstance(entity.data, dict) else {}
        cleaned_payload = WorldbookService._sanitize_character_payload({"data": data})
        cleaned_data = cleaned_payload.get("data") or {}

        faction_id = cleaned_data.get("faction_id") or cleaned_data.get("factionId")
        profile_ref = cleaned_data.get("profile_ref") or cleaned_data.get("profileRef")
        world_meta = cleaned_data.get("world_meta") or cleaned_data.get("worldMeta")

        return WorldbookCharacterEntity(
            id=entity.id,
            name=entity.name,
            faction_id=faction_id,
            profile_ref=profile_ref,
            world_meta=world_meta,
        )
