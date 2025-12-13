from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.orm import Mapped, mapped_column

from ..db.base import Base

from sqlalchemy import BigInteger, Integer as _Integer

BIGINT_PK_TYPE = BigInteger().with_variant(_Integer, "sqlite")
LONG_TEXT_TYPE = Text().with_variant(LONGTEXT, "mysql")


class RewriteHistory(Base):
    __tablename__ = "rewrite_history"

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id: Mapped[Optional[str]] = mapped_column(ForeignKey("novel_projects.id", ondelete="SET NULL"), index=True)
    chapter_id: Mapped[Optional[int]] = mapped_column(ForeignKey("chapters.id", ondelete="SET NULL"), index=True)
    paragraph_index: Mapped[Optional[int]] = mapped_column(Integer)
    sentence_index: Mapped[Optional[int]] = mapped_column(Integer)
    char_range: Mapped[Optional[dict]] = mapped_column(JSON)
    original_text: Mapped[str] = mapped_column(LONG_TEXT_TYPE, nullable=False)
    suggestions_json: Mapped[dict] = mapped_column(JSON, nullable=False)
    chosen_suggestion_id: Mapped[Optional[str]] = mapped_column(String(64))
    style_hint: Mapped[Optional[str]] = mapped_column(String(64))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class RewritePreference(Base):
    __tablename__ = "rewrite_preferences"

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True
    )
    preference_json: Mapped[Optional[dict]] = mapped_column(JSON)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
