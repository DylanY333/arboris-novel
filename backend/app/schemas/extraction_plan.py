from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field


class ExtractionPlanTask(BaseModel):
    dimension: str = Field(..., description="拆解維度，例如 characters / timeline / 自訂")
    prompt_name: str = Field(..., description="對應使用的提示詞名稱")
    total_chunks: int = Field(..., ge=0, description="此維度總共需要處理的 chunk 數")
    cached_chunks: int = Field(..., ge=0, description="已命中快取的 chunk 數")
    new_chunks: int = Field(..., ge=0, description="需要重新送交 LLM 的 chunk 數")
    needs_llm: bool = Field(..., description="是否仍需調用 LLM")


class ExtractionPlanPreview(BaseModel):
    import_id: int = Field(..., description="導入記錄 ID")
    chunk_count: int = Field(..., ge=0, description="文本切分後的唯一 chunk 數")
    expected_requests: int = Field(..., ge=0, description="所有維度合計預期的 LLM 請求數")
    cached_requests: int = Field(..., ge=0, description="其中命中快取的請求數")
    new_requests: int = Field(..., ge=0, description="需要重新調用 LLM 的請求數")
    tasks: List[ExtractionPlanTask]
