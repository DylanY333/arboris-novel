from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, Integer as _Integer, JSON, DateTime, String, Text, func, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.mysql import LONGTEXT

from ..db.base import Base

BIGINT_PK_TYPE = BigInteger().with_variant(_Integer, "sqlite")
LONG_TEXT_TYPE = Text().with_variant(LONGTEXT, "mysql")


class PromptModule(Base):
    """模組化提示詞定義。"""

    __tablename__ = "prompt_modules"
    __table_args__ = (UniqueConstraint("module_id", name="uq_prompt_module_module_id"),)

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    module_id: Mapped[str] = mapped_column(String(128), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(64))
    sub_category: Mapped[Optional[str]] = mapped_column(String(64))
    tags: Mapped[Optional[list]] = mapped_column(JSON)
    inputs: Mapped[Optional[dict]] = mapped_column(JSON)
    prompt: Mapped[Optional[str]] = mapped_column(LONG_TEXT_TYPE)
    style: Mapped[Optional[str]] = mapped_column(String(128))
    examples: Mapped[Optional[list]] = mapped_column(JSON)
    version: Mapped[Optional[str]] = mapped_column(String(32))
    lang: Mapped[Optional[str]] = mapped_column(String(16))
    source: Mapped[Optional[str]] = mapped_column(String(128))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
