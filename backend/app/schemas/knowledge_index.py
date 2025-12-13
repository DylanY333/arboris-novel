from __future__ import annotations

from typing import Any, List, Optional
from pydantic import BaseModel


class KnowledgeIndexBase(BaseModel):
    source_path: str
    category: Optional[str] = None
    sub_category: Optional[str] = None
    tags: Optional[List[str]] = None
    hash: Optional[str] = None
    summary: Optional[str] = None
    meta: Optional[dict[str, Any]] = None


class KnowledgeIndexCreate(KnowledgeIndexBase):
    """新增索引條目。"""


class KnowledgeIndexRead(KnowledgeIndexBase):
    id: int

    class Config:
        from_attributes = True
