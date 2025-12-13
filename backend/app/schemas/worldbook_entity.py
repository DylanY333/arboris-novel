from __future__ import annotations

from typing import Optional
from pydantic import BaseModel


class WorldbookEntityBase(BaseModel):
  project_id: str
  name: str
  entity_type: str  # character / faction / location / item / event ...
  summary: Optional[str] = None


class WorldbookEntityCreate(WorldbookEntityBase):
  pass


class WorldbookEntityUpdate(BaseModel):
  name: Optional[str] = None
  entity_type: Optional[str] = None
  summary: Optional[str] = None


class WorldbookEntityRead(WorldbookEntityBase):
  id: int

  class Config:
    from_attributes = True
