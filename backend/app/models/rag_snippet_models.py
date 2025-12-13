from __future__ import annotations

from typing import Any, Dict, Optional, Union

from pydantic import BaseModel, Field


class RagSnippet(BaseModel):
    document_id: Optional[str] = None
    chunk_id: Optional[Union[str, int]] = None
    text: str
    score: float = Field(default=0.0)
    metadata: Optional[Dict[str, Any]] = None


class RagPayloadResponse(BaseModel):
    user_prompt: str
    rag_snippets: list[RagSnippet]
    base_payload: Optional[Dict[str, Any]] = None
