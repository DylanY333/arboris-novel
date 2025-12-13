from __future__ import annotations

from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class ChatAssistantCommand(BaseModel):
    project_id: Optional[str] = Field(
        default=None,
        description="與指令相關的專案 ID；查詢專案級資訊時必填",
    )
    chapter_id: Optional[int] = Field(
        default=None,
        description="（可選）章節 ID，若指定則針對該章節進行查詢",
    )
    message: str = Field(description="使用者輸入的自然語言指令")


class ChatAssistantResponse(BaseModel):
    intent: str = Field(description="解析後的意圖名稱")
    summary: str = Field(description="給使用者的摘要回覆")
    payload: Dict[str, Any] = Field(default_factory=dict, description="對應意圖的原始資料")
