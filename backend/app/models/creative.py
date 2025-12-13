from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import DECIMAL, ForeignKey, String, Text, JSON, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base import Base


class CreativeNode(Base):
    __tablename__ = "creative_nodes"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("novel_projects.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    type: Mapped[str] = mapped_column(String(32), nullable=False)
    summary: Mapped[Optional[str]] = mapped_column(Text)
    payload_json: Mapped[Optional[dict]] = mapped_column(JSON)
    version: Mapped[int] = mapped_column(default=1)
    parent_id: Mapped[Optional[int]] = mapped_column(ForeignKey("creative_nodes.id", ondelete="SET NULL"))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())

    parent: Mapped[Optional["CreativeNode"]] = relationship(remote_side="CreativeNode.id")


class CreativeEdge(Base):
    __tablename__ = "creative_edges"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("novel_projects.id", ondelete="CASCADE"), nullable=False)
    src_id: Mapped[int] = mapped_column(ForeignKey("creative_nodes.id", ondelete="CASCADE"), nullable=False)
    dst_id: Mapped[int] = mapped_column(ForeignKey("creative_nodes.id", ondelete="CASCADE"), nullable=False)
    rel: Mapped[str] = mapped_column(String(32), nullable=False)
    weight: Mapped[float] = mapped_column(DECIMAL(5, 2), default=1.0)
    note: Mapped[Optional[str]] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    src: Mapped[CreativeNode] = relationship(foreign_keys=[src_id])
    dst: Mapped[CreativeNode] = relationship(foreign_keys=[dst_id])


class IdeaEvaluationRecord(Base):
    __tablename__ = "idea_evaluations"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    project_id: Mapped[str] = mapped_column(ForeignKey("novel_projects.id", ondelete="CASCADE"), nullable=False)
    node_id: Mapped[Optional[int]] = mapped_column(ForeignKey("creative_nodes.id", ondelete="SET NULL"))
    novelty: Mapped[float] = mapped_column(DECIMAL(4, 2))
    consistency: Mapped[float] = mapped_column(DECIMAL(4, 2))
    coherence: Mapped[float] = mapped_column(DECIMAL(4, 2))
    usability: Mapped[float] = mapped_column(DECIMAL(4, 2))
    comments: Mapped[Optional[dict]] = mapped_column(JSON)
    decided_by_council: Mapped[bool] = mapped_column(default=False)
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    node: Mapped[Optional[CreativeNode]] = relationship()
