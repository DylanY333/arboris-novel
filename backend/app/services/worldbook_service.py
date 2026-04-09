from __future__ import annotations

import logging
from typing import Any, Dict, Iterable, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from ..models import WorldbookEntity
from ..repositories.worldbook_repository import WorldbookRepository
from ..schemas.rag import RAGSearchRequest, WorldbookFilters, WorldbookHints
from ..schemas.worldbook import (
    WorldbookCharacterEntity,
    WorldbookCharacterWithProfile,
    WorldbookEntityCreate,
    WorldbookEntityUpdate,
)
from .character_service import CharacterService, get_character_service
from .rag_engine_service import RagEngineService


logger = logging.getLogger(__name__)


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
        if not project_id:
            return self._empty_context()

        entities = await self.repo.list_by_project(project_id)
        world_entities = []
        characters = []
        items = []
        events = []

        for entity in entities:
            brief = self._build_entity_brief(entity)
            entity_type = (entity.entity_type or "").strip().lower()
            if entity_type == "character":
                characters.append(brief)
            elif entity_type in {"item", "skill"}:
                items.append(brief)
            elif entity_type == "event":
                events.append(brief)
            else:
                world_entities.append(brief)

        return {
            "world_entities": world_entities,
            "characters": characters,
            "items": items,
            "events": events,
            "novel_memory": {
                "character_states": {},
                "open_loops": [],
                "resolved_loops": [],
                "notes": None,
            },
        }

    async def get_entity_context_details(self, entity: WorldbookEntity) -> Dict[str, Any]:
        rag_details = await self._search_related_rag_snippets(entity)
        return {
            "recent_notes": self._extract_recent_notes(entity),
            "related_rag_snippets": rag_details["snippets"],
            "retrieval_provenance": rag_details["provenance"],
        }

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

    @staticmethod
    def _build_entity_brief(entity: WorldbookEntity) -> Dict[str, Any]:
        tags = entity.tags if isinstance(entity.tags, list) else []
        return {
            "id": str(entity.id),
            "type": entity.entity_type,
            "name": entity.name,
            "summary": entity.summary,
            "tags": tags,
        }

    @staticmethod
    def _empty_context() -> Dict[str, Any]:
        return {
            "world_entities": [],
            "characters": [],
            "items": [],
            "events": [],
            "novel_memory": {
                "character_states": {},
                "open_loops": [],
                "resolved_loops": [],
                "notes": None,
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

    async def _search_related_rag_snippets(self, entity: WorldbookEntity) -> Dict[str, Any]:
        if not entity.project_id or not entity.name:
            return self._empty_rag_result(strategy="unavailable")

        query_parts = [entity.name]
        if entity.summary:
            query_parts.append(entity.summary)
        if isinstance(entity.tags, list) and entity.tags:
            query_parts.extend(str(tag) for tag in entity.tags[:3] if tag)

        query = " ".join(part.strip() for part in query_parts if isinstance(part, str) and part.strip())
        if not query:
            return self._empty_rag_result(strategy="unavailable")

        entity_filters = self._build_worldbook_filters(entity)
        entity_hints = self._build_worldbook_hints(entity)

        try:
            rag_service = RagEngineService(session=self.session)
            response = await rag_service.search(
                RAGSearchRequest(
                    query=query,
                    keyword=entity.name,
                    project_id=entity.project_id,
                    top_k=3,
                    worldbook_filters=entity_filters,
                    worldbook_hints=entity_hints,
                )
            )
        except Exception:
            logger.exception("Worldbook entity context RAG enrichment failed", extra={"entity_id": entity.id})
            return self._empty_rag_result(
                strategy="error",
                filters_applied=entity_filters is not None,
                hints_applied=entity_hints is not None,
            )

        snippets = self._extract_snippets(response)
        if snippets or not entity_hints:
            return self._rag_result(
                snippets=snippets,
                strategy="entity_linked" if snippets else "no_match",
                filters_applied=entity_filters is not None,
                hints_applied=entity_hints is not None,
            )

        try:
            fallback_response = await rag_service.search(
                RAGSearchRequest(
                    query=query,
                    keyword=entity.name,
                    project_id=entity.project_id,
                    top_k=3,
                    worldbook_hints=entity_hints,
                )
            )
        except Exception:
            logger.exception("Worldbook entity context RAG fallback enrichment failed", extra={"entity_id": entity.id})
            return self._empty_rag_result(
                strategy="error",
                filters_applied=entity_filters is not None,
                hints_applied=entity_hints is not None,
                fallback_used=True,
            )
        return self._rag_result(
            snippets=self._extract_snippets(fallback_response),
            strategy="hint_fallback" if getattr(fallback_response, "hits", []) else "no_match",
            filters_applied=entity_filters is not None,
            hints_applied=entity_hints is not None,
            fallback_used=True,
        )

    @staticmethod
    def _extract_snippets(response: Any) -> list[str]:
        snippets: list[str] = []
        for hit in getattr(response, "hits", []):
            candidate = (getattr(hit, "text", None) or getattr(hit, "content", None) or "").strip()
            if candidate and candidate not in snippets:
                snippets.append(candidate)
        return snippets[:3]

    @staticmethod
    def _rag_result(
        *,
        snippets: list[str],
        strategy: str,
        filters_applied: bool,
        hints_applied: bool,
        fallback_used: bool = False,
    ) -> Dict[str, Any]:
        return {
            "snippets": snippets,
            "provenance": {
                "strategy": strategy,
                "worldbook_filters_applied": filters_applied,
                "worldbook_hints_applied": hints_applied,
                "fallback_used": fallback_used,
                "snippet_count": len(snippets),
            },
        }

    @staticmethod
    def _empty_rag_result(
        *,
        strategy: str,
        filters_applied: bool = False,
        hints_applied: bool = False,
        fallback_used: bool = False,
    ) -> Dict[str, Any]:
        return WorldbookService._rag_result(
            snippets=[],
            strategy=strategy,
            filters_applied=filters_applied,
            hints_applied=hints_applied,
            fallback_used=fallback_used,
        )

    @staticmethod
    def _build_worldbook_filters(entity: WorldbookEntity) -> Optional[WorldbookFilters]:
        entity_id = str(entity.id) if entity.id is not None else None
        if not entity_id:
            return None
        payload: Dict[str, Any] = {"entity_ids": [entity_id]}
        entity_type = (entity.entity_type or "").strip().lower()
        if entity_type == "character":
            payload["character_ids"] = [entity_id]
        elif entity_type in {"item", "skill"}:
            payload["item_ids"] = [entity_id]
        elif entity_type == "faction":
            payload["faction_ids"] = [entity_id]
        elif entity_type in {"world", "region", "location"}:
            payload["location_ids"] = [entity_id]
        return WorldbookFilters(**payload)

    @staticmethod
    def _build_worldbook_hints(entity: WorldbookEntity) -> Optional[WorldbookHints]:
        entity_id = str(entity.id) if entity.id is not None else None
        payload: Dict[str, Any] = {}
        if entity_id:
            payload["entity_ids"] = [entity_id]

        entity_type = (entity.entity_type or "").strip().lower()
        if entity_type == "character" and entity_id:
            payload["character_ids"] = [entity_id]
        elif entity_type in {"item", "skill"} and entity_id:
            payload["item_ids"] = [entity_id]
        elif entity_type == "faction" and entity_id:
            payload["faction_ids"] = [entity_id]
        elif entity_type in {"world", "region", "location"} and entity_id:
            payload["location_ids"] = [entity_id]

        if isinstance(entity.tags, list) and entity.tags:
            payload["tags"] = [str(tag) for tag in entity.tags if tag]

        data = entity.data if isinstance(entity.data, dict) else {}
        relation_types = []
        for rel in data.get("relations") or []:
            if not isinstance(rel, dict):
                continue
            rel_type = rel.get("relation_type") or rel.get("type")
            if rel_type:
                relation_types.append(str(rel_type))
        if relation_types:
            payload["relation_types"] = sorted(set(relation_types))

        return WorldbookHints(**payload) if payload else None
