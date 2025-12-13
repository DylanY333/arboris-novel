from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class PromptBase(BaseModel):
    """Prompt 基础模型。"""

    name: str = Field(..., description="唯一标识，用于代码引用")
    title: Optional[str] = Field(default=None, description="可读标题")
    content: str = Field(..., description="提示词具体内容")
    tags: Optional[List[str]] = Field(default=None, description="标签集合")


class PromptCreate(PromptBase):
    """创建 Prompt 时使用的模型。"""

    pass


class PromptUpdate(BaseModel):
    """更新 Prompt 时使用的模型。"""

    title: Optional[str] = Field(default=None)
    content: Optional[str] = Field(default=None)
    tags: Optional[List[str]] = Field(default=None)


class PromptDefaultStatus(BaseModel):
    has_default: bool = True
    in_sync: bool = False
    char_delta: int = 0
    line_delta: int = 0
    baseline_chars: int = 0
    current_chars: int = 0


class PromptRead(PromptBase):
    """对外暴露的 Prompt 数据结构。"""

    id: int
    stage: Optional[str] = Field(default=None, description="所屬流程階段")
    description: Optional[str] = Field(default=None, description="提示詞描述")
    source_path: Optional[str] = Field(default=None, description="預設檔案來源（如存在）")
    default_status: Optional[PromptDefaultStatus] = None

    class Config:
        from_attributes = True

    @classmethod
    def model_validate(cls, obj: Any, *args: Any, **kwargs: Any) -> "PromptRead":  # type: ignore[override]
        """在转换 ORM 模型时，将字符串标签拆分为列表。"""
        if hasattr(obj, "id") and hasattr(obj, "name"):
            raw_tags = getattr(obj, "tags", None)
            if isinstance(raw_tags, str):
                processed = [tag for tag in raw_tags.split(",") if tag]
            elif isinstance(raw_tags, list):
                processed = raw_tags
            else:
                processed = None
            data = {
                "id": getattr(obj, "id"),
                "name": getattr(obj, "name"),
                "title": getattr(obj, "title", None),
                "content": getattr(obj, "content", None),
                "tags": processed,
            }
            return super().model_validate(data, *args, **kwargs)
        return super().model_validate(obj, *args, **kwargs)


class PromptDefaultResponse(BaseModel):
    name: str
    title: Optional[str]
    content: str
    source_path: Optional[str]


class PromptVersionRead(BaseModel):
    prompt_id: int
    version: int
    title: Optional[str]
    content: str
    tags: Optional[List[str]] = None
    created_at: datetime
    created_by: Optional[str] = None

    class Config:
        from_attributes = True

    @classmethod
    def model_validate(cls, obj: Any, *args: Any, **kwargs: Any) -> "PromptVersionRead":  # type: ignore[override]
        if hasattr(obj, "prompt_id") and hasattr(obj, "version"):
            raw_tags = getattr(obj, "tags", None)
            if isinstance(raw_tags, str):
                processed = [tag for tag in raw_tags.split(",") if tag]
            elif isinstance(raw_tags, list):
                processed = raw_tags
            else:
                processed = None
            data = {
                "prompt_id": getattr(obj, "prompt_id"),
                "version": getattr(obj, "version"),
                "title": getattr(obj, "title", None),
                "content": getattr(obj, "content", ""),
                "tags": processed,
                "created_at": getattr(obj, "created_at"),
                "created_by": getattr(obj, "created_by", None),
            }
            return super().model_validate(data, *args, **kwargs)
        return super().model_validate(obj, *args, **kwargs)
