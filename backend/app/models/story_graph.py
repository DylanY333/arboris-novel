from __future__ import annotations

from datetime import datetime
from typing import Optional, TYPE_CHECKING

from sqlalchemy import DateTime, Float, ForeignKey, Integer, JSON, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import BigInteger

from ..db.base import Base

if TYPE_CHECKING:
    from .novel import Chapter, NovelProject
    from .user import User

BIGINT_PK_TYPE = BigInteger().with_variant(Integer, "sqlite")


class StoryGraphNode(Base):
    """知識圖譜節點，用於統一管理角色、事件、場景等關鍵元素。"""

    __tablename__ = "story_graph_nodes"

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(
        ForeignKey("novel_projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    node_type: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    summary: Mapped[Optional[str]] = mapped_column(Text)
    resource_type: Mapped[Optional[str]] = mapped_column(String(32))
    resource_id: Mapped[Optional[int]] = mapped_column(BIGINT_PK_TYPE, nullable=True)
    data: Mapped[Optional[dict]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    project: Mapped["NovelProject"] = relationship("NovelProject", back_populates="graph_nodes")
    owner: Mapped["User"] = relationship("User", back_populates="story_graph_nodes")
    edges_out: Mapped[list["StoryGraphEdge"]] = relationship(
        "StoryGraphEdge",
        back_populates="source_node",
        cascade="all, delete-orphan",
        foreign_keys="StoryGraphEdge.source_node_id",
    )
    edges_in: Mapped[list["StoryGraphEdge"]] = relationship(
        "StoryGraphEdge",
        back_populates="target_node",
        cascade="all, delete-orphan",
        foreign_keys="StoryGraphEdge.target_node_id",
    )
    snapshots: Mapped[list["CharacterStateSnapshot"]] = relationship(
        "CharacterStateSnapshot",
        back_populates="node",
        cascade="all, delete-orphan",
    )


class StoryGraphEdge(Base):
    """知識圖譜邊，用於描述節點之間的關係。"""

    __tablename__ = "story_graph_edges"

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(
        ForeignKey("novel_projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    source_node_id: Mapped[int] = mapped_column(
        ForeignKey("story_graph_nodes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    target_node_id: Mapped[int] = mapped_column(
        ForeignKey("story_graph_nodes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    relation_type: Mapped[str] = mapped_column(String(64), nullable=False)
    weight: Mapped[float] = mapped_column(Float, default=1.0)
    description: Mapped[Optional[str]] = mapped_column(Text)
    data: Mapped[Optional[dict]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    project: Mapped["NovelProject"] = relationship("NovelProject", back_populates="graph_edges")
    owner: Mapped["User"] = relationship("User", back_populates="story_graph_edges")
    source_node: Mapped["StoryGraphNode"] = relationship(
        "StoryGraphNode",
        foreign_keys=[source_node_id],
        back_populates="edges_out",
    )
    target_node: Mapped["StoryGraphNode"] = relationship(
        "StoryGraphNode",
        foreign_keys=[target_node_id],
        back_populates="edges_in",
    )


class CharacterStateSnapshot(Base):
    """角色狀態快照，記錄角色在特定章節或時間節點的狀態。"""

    __tablename__ = "character_state_snapshots"

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(
        ForeignKey("novel_projects.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    node_id: Mapped[int] = mapped_column(
        ForeignKey("story_graph_nodes.id", ondelete="CASCADE"), nullable=False, index=True
    )
    chapter_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("chapters.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    time_marker: Mapped[Optional[str]] = mapped_column(String(255))
    summary: Mapped[Optional[str]] = mapped_column(Text)
    state: Mapped[Optional[dict]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    project: Mapped["NovelProject"] = relationship("NovelProject", back_populates="character_snapshots")
    owner: Mapped["User"] = relationship("User", back_populates="character_state_snapshots")
    node: Mapped["StoryGraphNode"] = relationship("StoryGraphNode", back_populates="snapshots")
    chapter: Mapped[Optional["Chapter"]] = relationship("Chapter")
