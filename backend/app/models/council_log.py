from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, DateTime, ForeignKey, Integer, JSON, Numeric, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base import Base

BIGINT_PK_TYPE = BigInteger().with_variant(Integer, "sqlite")


class CouncilLog(Base):
    __tablename__ = "council_logs"

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("novel_projects.id", ondelete="CASCADE"), nullable=False)
    chapter_id: Mapped[Optional[int]] = mapped_column(ForeignKey("chapters.id", ondelete="SET NULL"))
    topic: Mapped[str] = mapped_column(String(255), nullable=False)
    session_mode: Mapped[str] = mapped_column(String(32), default="single")
    briefing_json: Mapped[Optional[dict]] = mapped_column(JSON)
    amendments_json: Mapped[Optional[dict]] = mapped_column(JSON)
    critiques_json: Mapped[Optional[dict]] = mapped_column(JSON)
    votes_json: Mapped[Optional[dict]] = mapped_column(JSON)
    shadow_test_json: Mapped[Optional[dict]] = mapped_column(JSON)
    decision: Mapped[Optional[str]] = mapped_column(String(32))
    patch_json: Mapped[Optional[dict]] = mapped_column(JSON)
    token_prompt: Mapped[int] = mapped_column(Integer, default=0)
    token_completion: Mapped[int] = mapped_column(Integer, default=0)
    cost: Mapped[float] = mapped_column(Numeric(12, 6), default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    project: Mapped["NovelProject"] = relationship("NovelProject", back_populates="council_logs")
    chapter: Mapped[Optional["Chapter"]] = relationship("Chapter", back_populates="council_logs")
