from __future__ import annotations

from typing import Any, Dict, List, Optional

from sqlalchemy import ForeignKey, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base import Base


class LLMConfig(Base):
    """用户自定义的 LLM 接入配置。"""

    __tablename__ = "llm_configs"

    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    llm_provider_url: Mapped[Optional[str]] = mapped_column(Text())
    llm_provider_api_key: Mapped[Optional[str]] = mapped_column(Text())
    llm_provider_model: Mapped[Optional[str]] = mapped_column(Text())
    embedding_provider: Mapped[Optional[str]] = mapped_column(Text())
    embedding_base_url: Mapped[Optional[str]] = mapped_column(Text())
    embedding_api_key: Mapped[Optional[str]] = mapped_column(Text())
    embedding_model: Mapped[Optional[str]] = mapped_column(Text())
    rerank_provider: Mapped[Optional[str]] = mapped_column(Text())
    rerank_model: Mapped[Optional[str]] = mapped_column(Text())
    council_config: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSON)
    flow_overrides: Mapped[Optional[List[Dict[str, Any]]]] = mapped_column(JSON)

    user: Mapped["User"] = relationship("User", back_populates="llm_config")
