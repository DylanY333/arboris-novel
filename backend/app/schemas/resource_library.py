from __future__ import annotations

from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class GlobalCharacterBase(BaseModel):
    name: str
    identity: Optional[str] = None
    personality: Optional[str] = None
    goals: Optional[str] = None
    abilities: Optional[str] = None
    background_story: Optional[str] = None
    appearance: Optional[str] = None
    tags: Optional[List[str]] = None
    source: Optional[str] = Field(default="manual", max_length=50)


class GlobalCharacterCreate(GlobalCharacterBase):
    is_public: bool = False


class GlobalCharacterUpdate(GlobalCharacterBase):
    is_public: Optional[bool] = None


class GlobalCharacterRead(GlobalCharacterBase):
    id: int
    user_id: int
    is_public: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GlobalWorldSettingBase(BaseModel):
    name: str
    description: Optional[str] = None
    core_rules: Optional[str] = None
    key_locations: Optional[dict] = None
    factions: Optional[dict] = None
    technology_level: Optional[str] = None
    magic_system: Optional[str] = None
    tags: Optional[List[str]] = None
    source: Optional[str] = Field(default="manual", max_length=50)


class GlobalWorldSettingCreate(GlobalWorldSettingBase):
    is_public: bool = False


class GlobalWorldSettingUpdate(GlobalWorldSettingBase):
    is_public: Optional[bool] = None


class GlobalWorldSettingRead(GlobalWorldSettingBase):
    id: int
    user_id: int
    is_public: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GlobalEventBase(BaseModel):
    name: str
    summary: Optional[str] = None
    time_hint: Optional[str] = None
    location: Optional[str] = None
    participants: Optional[dict] = None
    impact: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[List[str]] = None
    source: Optional[str] = Field(default="manual", max_length=50)


class GlobalEventCreate(GlobalEventBase):
    is_public: bool = False


class GlobalEventUpdate(GlobalEventBase):
    is_public: Optional[bool] = None


class GlobalEventRead(GlobalEventBase):
    id: int
    user_id: int
    is_public: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GlobalOrganizationBase(BaseModel):
    name: str
    org_type: Optional[str] = None
    influence: Optional[str] = None
    leaders: Optional[dict] = None
    goals: Optional[str] = None
    description: Optional[str] = None
    headquarters: Optional[str] = None
    tags: Optional[List[str]] = None
    source: Optional[str] = Field(default="manual", max_length=50)


class GlobalOrganizationCreate(GlobalOrganizationBase):
    is_public: bool = False


class GlobalOrganizationUpdate(GlobalOrganizationBase):
    is_public: Optional[bool] = None


class GlobalOrganizationRead(GlobalOrganizationBase):
    id: int
    user_id: int
    is_public: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class GlobalArtifactBase(BaseModel):
    name: str
    category: Optional[str] = None
    abilities: Optional[str] = None
    limitations: Optional[str] = None
    origin: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[List[str]] = None
    source: Optional[str] = Field(default="manual", max_length=50)


class GlobalArtifactCreate(GlobalArtifactBase):
    is_public: bool = False


class GlobalArtifactUpdate(GlobalArtifactBase):
    is_public: Optional[bool] = None


class GlobalArtifactRead(GlobalArtifactBase):
    id: int
    user_id: int
    is_public: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProjectResourceLinkRead(BaseModel):
    id: int
    project_id: str
    resource_type: str
    resource_id: int
    link_mode: str
    local_data: Optional[dict] = None
    created_at: datetime

    class Config:
        from_attributes = True


class NovelImportRead(BaseModel):
    id: int
    user_id: int
    project_id: Optional[str] = None
    filename: str
    file_size: int
    file_format: str
    extraction_status: str
    extraction_result: Optional[dict] = None
    dimension_status: Optional[dict] = None
    progress_percent: int = 0
    current_chunk: int = 0
    total_chunks: int = 0
    new_chunk_count: int = 0
    cached_chunk_count: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class ExtractionOptions(BaseModel):
    extract_characters: bool = True
    extract_world_settings: bool = True
    extract_relationships: bool = True
    extract_timeline: bool = False
    extract_plot_points: bool = False
    custom_dimensions: Optional[List[str]] = None


class LinkResourceRequest(BaseModel):
    project_id: str
    resource_type: Literal["character", "world_setting", "event", "organization", "artifact"]
    resource_id: int
    link_mode: Literal["copy", "reference"] = "reference"
    local_data: Optional[dict] = None


class UnlinkResourceRequest(BaseModel):
    project_id: str
    resource_type: Optional[str] = None
    resource_id: Optional[int] = None
