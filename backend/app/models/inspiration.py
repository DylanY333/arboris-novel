from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, Integer as _Integer, JSON, DateTime, Float, ForeignKey, String, Text, func
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base import Base

BIGINT_PK_TYPE = BigInteger().with_variant(_Integer, "sqlite")
LONG_TEXT_TYPE = Text().with_variant(LONGTEXT, "mysql")


class InspirationCaptured(Base):
    __tablename__ = "inspiration_captured"

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    source_type: Mapped[str] = mapped_column(String(64), nullable=False)
    source_url: Mapped[Optional[str]] = mapped_column(Text)
    raw_text: Mapped[Optional[str]] = mapped_column(LONG_TEXT_TYPE)
    tags: Mapped[Optional[dict]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    highlights: Mapped[list["HighlightNode"]] = relationship(
        "HighlightNode", back_populates="inspiration", cascade="all, delete-orphan"
    )
    scenario_templates: Mapped[list["ScenarioTemplate"]] = relationship(
        "ScenarioTemplate", back_populates="inspiration", cascade="all, delete-orphan"
    )


class HighlightNode(Base):
    __tablename__ = "highlight_nodes"

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    inspiration_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("inspiration_captured.id", ondelete="SET NULL"), nullable=True, index=True
    )
    project_id: Mapped[Optional[str]] = mapped_column(
        ForeignKey("novel_projects.id", ondelete="SET NULL"), nullable=True, index=True
    )
    chapter_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("chapters.id", ondelete="SET NULL"), nullable=True, index=True
    )
    type: Mapped[str] = mapped_column(String(64), nullable=False)
    text: Mapped[str] = mapped_column(LONG_TEXT_TYPE, nullable=False)
    strength: Mapped[Optional[float]] = mapped_column(Float)
    meta: Mapped[Optional[dict]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    inspiration: Mapped[Optional[InspirationCaptured]] = relationship("InspirationCaptured", back_populates="highlights")


class ScenarioTemplate(Base):
    __tablename__ = "scenario_templates"

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    inspiration_id: Mapped[int] = mapped_column(
        ForeignKey("inspiration_captured.id", ondelete="CASCADE"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[Optional[str]] = mapped_column(Text)
    roles: Mapped[Optional[dict]] = mapped_column(JSON)
    conflict: Mapped[Optional[str]] = mapped_column(Text)
    meta: Mapped[Optional[dict]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    inspiration: Mapped[InspirationCaptured] = relationship("InspirationCaptured", back_populates="scenario_templates")
