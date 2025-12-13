from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class CITAFSignals(BaseModel):
    contradictions: List[str] = Field(default_factory=list)
    instincts: List[str] = Field(default_factory=list)
    triggers: List[str] = Field(default_factory=list)
    aspirations: List[str] = Field(default_factory=list)
    fears: List[str] = Field(default_factory=list)


class CharacterProfilePatch(BaseModel):
    identity_core: Optional[Dict[str, Any]] = None
    psychology: Optional[Dict[str, Any]] = None
    voice: Optional[Dict[str, Any]] = None
    citaf: Optional[CITAFSignals] = None
    tags: Optional[List[str]] = None

    def is_empty(self) -> bool:
        return not any([self.identity_core, self.psychology, self.voice, self.citaf, self.tags])


class CharacterAnalysisResult(BaseModel):
    patch: CharacterProfilePatch
    citaf: CITAFSignals
