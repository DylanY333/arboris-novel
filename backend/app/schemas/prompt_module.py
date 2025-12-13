from __future__ import annotations

from typing import Any, List, Optional
from pydantic import BaseModel, Field


class PromptModuleBase(BaseModel):
    module_id: str = Field(..., description="模組唯一 ID，例如 module.outline.3act")
    name: str
    category: Optional[str] = None
    sub_category: Optional[str] = None
    tags: Optional[List[str]] = None
    inputs: Optional[dict[str, Any]] = None
    prompt: Optional[str] = None
    style: Optional[str] = None
    examples: Optional[list[dict[str, Any]]] = None
    version: Optional[str] = None
    lang: Optional[str] = None
    source: Optional[str] = None


class PromptModuleCreate(PromptModuleBase):
    """用於新增模組。"""


class PromptModuleUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    sub_category: Optional[str] = None
    tags: Optional[List[str]] = None
    inputs: Optional[dict[str, Any]] = None
    prompt: Optional[str] = None
    style: Optional[str] = None
    examples: Optional[list[dict[str, Any]]] = None
    version: Optional[str] = None
    lang: Optional[str] = None
    source: Optional[str] = None


class PromptModuleRead(PromptModuleBase):
    id: int

    class Config:
        from_attributes = True
