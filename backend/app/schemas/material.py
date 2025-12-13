from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class MaterialCategoryBase(BaseModel):
    name: str
    description: Optional[str] = None
    parent_id: Optional[int] = Field(default=None, description="父級分類 ID")
    sort_order: int = 0


class MaterialCategoryCreate(MaterialCategoryBase):
    slug: Optional[str] = None


class MaterialCategoryUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    description: Optional[str] = None
    parent_id: Optional[int] = None
    sort_order: Optional[int] = None


class MaterialCategoryRead(MaterialCategoryBase):
    slug: str
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MaterialAttachmentRead(BaseModel):
    id: int
    filename: str
    file_type: Optional[str] = None
    storage_path: str
    file_size: int
    checksum: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class MaterialBase(BaseModel):
    title: str
    subtitle: Optional[str] = None
    summary: Optional[str] = None
    content: Optional[str] = None
    category_id: Optional[int] = Field(default=None, description="所屬分類")
    source: Optional[str] = None
    source_type: Optional[str] = None
    imported_from: Optional[str] = None
    tags: Optional[List[str]] = None
    extra_metadata: Optional[dict] = Field(default=None, alias="extra_metadata")


class MaterialCreate(MaterialBase):
    status: str = "draft"
    is_public: bool = False


class MaterialUpdate(BaseModel):
    title: Optional[str] = None
    subtitle: Optional[str] = None
    summary: Optional[str] = None
    content: Optional[str] = None
    category_id: Optional[int] = None
    source: Optional[str] = None
    source_type: Optional[str] = None
    imported_from: Optional[str] = None
    tags: Optional[List[str]] = None
    extra_metadata: Optional[dict] = Field(default=None, alias="extra_metadata")
    status: Optional[str] = None
    is_public: Optional[bool] = None


class MaterialRead(MaterialBase):
    id: int
    user_id: Optional[int] = None
    status: str
    is_public: bool
    created_at: datetime
    updated_at: datetime
    attachments: List[MaterialAttachmentRead] = Field(default_factory=list)

    class Config:
        from_attributes = True


class MaterialQuery(BaseModel):
    limit: int = Field(default=20, ge=1, le=100)
    offset: int = Field(default=0, ge=0)
    search: Optional[str] = None
    category_ids: Optional[List[int]] = None
    status: Optional[str] = None


class MaterialPublishRequest(BaseModel):
    is_public: bool = True
