from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, DateTime, Float, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base import Base

BIGINT_PK_TYPE = BigInteger().with_variant(Integer, "sqlite")


class RelationEdge(Base):
    """角色關係邊，支援隨章節累積的情感/衝突/義務強度。"""

    __tablename__ = "relation_edges"

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("novel_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    chapter_id: Mapped[Optional[int]] = mapped_column(ForeignKey("chapters.id", ondelete="SET NULL"), index=True)
    source_name: Mapped[str] = mapped_column(String(255), nullable=False)
    target_name: Mapped[str] = mapped_column(String(255), nullable=False)
    relation_type: Mapped[str] = mapped_column(String(32), nullable=False, doc="情感/衝突/義務/權力/秘密/生存")
    intensity: Mapped[int] = mapped_column(Integer, default=0, doc="強度 -10~+10")
    sentiment: Mapped[Optional[str]] = mapped_column(String(16))
    summary: Mapped[Optional[str]] = mapped_column(Text)
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    project = relationship("NovelProject")
    chapter = relationship("Chapter")


class PlotNode(Base):
    """深層劇情節點，對應事件/動機/世界規則等。"""

    __tablename__ = "plot_nodes"

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("novel_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    chapter_id: Mapped[Optional[int]] = mapped_column(ForeignKey("chapters.id", ondelete="SET NULL"), index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[Optional[str]] = mapped_column(Text)
    node_type: Mapped[Optional[str]] = mapped_column(String(32), doc="event/motive/rule/theme")
    sequence_label: Mapped[Optional[str]] = mapped_column(String(16), doc="好萊塢八序列 S1~S8")
    storyline: Mapped[Optional[str]] = mapped_column(String(16), doc="A/B/C/Shadow")
    time_marker: Mapped[Optional[str]] = mapped_column(String(64))
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    project = relationship("NovelProject")
    chapter = relationship("Chapter")
    outgoing_edges = relationship(
        "PlotEdge",
        back_populates="source",
        cascade="all, delete-orphan",
        foreign_keys="PlotEdge.src_id",
    )
    incoming_edges = relationship(
        "PlotEdge",
        back_populates="target",
        cascade="all, delete-orphan",
        foreign_keys="PlotEdge.dst_id",
    )


class PlotEdge(Base):
    """劇情因果/衝突邊。"""

    __tablename__ = "plot_edges"

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("novel_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    src_id: Mapped[int] = mapped_column(ForeignKey("plot_nodes.id", ondelete="CASCADE"), nullable=False, index=True)
    dst_id: Mapped[int] = mapped_column(ForeignKey("plot_nodes.id", ondelete="CASCADE"), nullable=False, index=True)
    rel: Mapped[str] = mapped_column(String(32), default="causes")
    weight: Mapped[float] = mapped_column(Float, default=1.0)
    note: Mapped[Optional[str]] = mapped_column(Text)
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    source = relationship("PlotNode", foreign_keys=[src_id], back_populates="outgoing_edges")
    target = relationship("PlotNode", foreign_keys=[dst_id], back_populates="incoming_edges")


class StorylineMap(Base):
    """章節與多層故事線（A/B/C/Shadow）的對應。"""

    __tablename__ = "storyline_map"

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("novel_projects.id", ondelete="CASCADE"), nullable=False, index=True)
    chapter_id: Mapped[Optional[int]] = mapped_column(ForeignKey("chapters.id", ondelete="SET NULL"), index=True)
    storyline: Mapped[str] = mapped_column(String(16), nullable=False)
    summary: Mapped[Optional[str]] = mapped_column(Text)
    metadata_json: Mapped[Optional[dict]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    project = relationship("NovelProject")
    chapter = relationship("Chapter")
