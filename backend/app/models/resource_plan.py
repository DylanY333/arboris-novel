from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base import Base

BIGINT_PK_TYPE = BigInteger().with_variant(Integer, "sqlite")


class ResourcePlan(Base):
    __tablename__ = "resource_plans"

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("novel_projects.id", ondelete="CASCADE"), nullable=False)
    chapter_id: Mapped[Optional[int]] = mapped_column(ForeignKey("chapters.id", ondelete="SET NULL"))
    source: Mapped[str] = mapped_column(String(32), default="resource_binder")

    cast_json: Mapped[Optional[dict]] = mapped_column(JSON)
    locations_json: Mapped[Optional[dict]] = mapped_column(JSON)
    props_json: Mapped[Optional[dict]] = mapped_column(JSON)
    rules_json: Mapped[Optional[dict]] = mapped_column(JSON)
    quotes_json: Mapped[Optional[dict]] = mapped_column(JSON)
    evidence_json: Mapped[Optional[dict]] = mapped_column(JSON)
    creative_refs_json: Mapped[Optional[dict]] = mapped_column(JSON)
    notes: Mapped[Optional[str]] = mapped_column(Text)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    project: Mapped["NovelProject"] = relationship("NovelProject", back_populates="resource_plans")
    chapter: Mapped[Optional["Chapter"]] = relationship("Chapter", back_populates="resource_plan", uselist=False)
