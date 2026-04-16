from __future__ import annotations

from typing import Any, List, Literal, Optional
from pydantic import BaseModel, Field

from .character import CharacterProfile


class WorldbookEntityBase(BaseModel):
    entity_type: str = Field(..., description="world/region/faction/race/character/item/skill/system/event等")
    name: str
    slug: Optional[str] = None
    summary: Optional[str] = None
    data: Optional[dict[str, Any]] = None
    tags: Optional[List[str]] = None
    source: Optional[str] = None
    project_id: Optional[str] = None


class WorldbookEntityCreate(WorldbookEntityBase):
    """建立世界書節點。"""


class WorldbookEntityUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    summary: Optional[str] = None
    data: Optional[dict[str, Any]] = None
    tags: Optional[List[str]] = None
    source: Optional[str] = None
    entity_type: Optional[str] = None


class WorldbookEntityRead(WorldbookEntityBase):
    id: int

    class Config:
        from_attributes = True


class WorldbookEntityBrief(BaseModel):
    id: str
    type: str
    name: str
    summary: Optional[str] = None
    tags: List[str] = Field(default_factory=list)


# Boundary note: CharacterProfile (CHAR) is the single source of truth for psychology/voice/growth.
# Worldbook character nodes keep only world-facing metadata plus a reference back to CharacterProfile.
class WorldbookCharacterWorldMeta(BaseModel):
    title: Optional[str] = Field(None, description="World-facing title or occupation.")
    current_location: Optional[str] = Field(None, description="Geographic or narrative location.")
    status: Optional[str] = Field(None, description="World-level status (e.g., alive, missing).")
    affiliations: List[str] = Field(default_factory=list, description="Secondary affiliations visible in the world.")
    notes: Optional[str] = Field(None, description="Diegetic notes/rumors; avoid inner psychology here.")


class WorldbookCharacterEntity(BaseModel):
    id: int
    name: str
    faction_id: Optional[int] = Field(default=None, alias="factionId")
    profile_ref: Optional[str] = Field(default=None, alias="profileRef")
    world_meta: Optional[WorldbookCharacterWorldMeta] = Field(default=None, alias="worldMeta")

    class Config:
        populate_by_name = True
        from_attributes = True


class WorldbookCharacterWithProfile(BaseModel):
    character: WorldbookCharacterEntity
    profile: Optional[CharacterProfile] = None


class NovelMemoryBrief(BaseModel):
    character_states: dict[str, Any] = Field(default_factory=dict)
    open_loops: List[str] = Field(default_factory=list)
    resolved_loops: List[str] = Field(default_factory=list)
    notes: Optional[str] = None


class WorldbookEntityContextSnippet(BaseModel):
    text: str


class WorldbookEntityContextProvenance(BaseModel):
    strategy: Literal["unavailable", "entity_linked", "hint_fallback", "no_match", "error"]
    worldbook_filters_applied: bool = False
    worldbook_hints_applied: bool = False
    fallback_used: bool = False
    snippet_count: int = 0


class WorldbookEntityContextResponse(BaseModel):
    entity: WorldbookEntityRead
    recent_notes: List[str] = Field(default_factory=list)
    related_rag_snippets: List[WorldbookEntityContextSnippet] = Field(default_factory=list)
    retrieval_provenance: WorldbookEntityContextProvenance


class WorldbookContextResponse(BaseModel):
    world_entities: List[WorldbookEntityBrief] = Field(default_factory=list)
    characters: List[WorldbookEntityBrief] = Field(default_factory=list)
    items: List[WorldbookEntityBrief] = Field(default_factory=list)
    events: List[WorldbookEntityBrief] = Field(default_factory=list)
    novel_memory: Optional[NovelMemoryBrief] = None
