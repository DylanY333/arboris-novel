from datetime import datetime
from typing import Optional, TYPE_CHECKING

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db.base import Base

if TYPE_CHECKING:
    from .resource_library import (
        GlobalArtifact,
        GlobalCharacter,
        GlobalEvent,
        GlobalOrganization,
        GlobalWorldSetting,
        NovelImport,
    )
    from .story_graph import CharacterStateSnapshot, StoryGraphEdge, StoryGraphNode


class User(Base):
    """用户主表，记录账号及权限信息。"""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    email: Mapped[Optional[str]] = mapped_column(String(128), unique=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    external_id: Mapped[Optional[str]] = mapped_column(String(255), unique=True)
    is_admin: Mapped[bool] = mapped_column(Boolean, default=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )

    # 关系映射
    novel_projects: Mapped[list["NovelProject"]] = relationship("NovelProject", back_populates="owner")
    llm_config: Mapped[Optional["LLMConfig"]] = relationship("LLMConfig", back_populates="user", uselist=False)
    global_characters: Mapped[list["GlobalCharacter"]] = relationship(
        "GlobalCharacter",
        back_populates="owner",
        cascade="all, delete-orphan",
    )
    global_world_settings: Mapped[list["GlobalWorldSetting"]] = relationship(
        "GlobalWorldSetting",
        back_populates="owner",
        cascade="all, delete-orphan",
    )
    global_events: Mapped[list["GlobalEvent"]] = relationship(
        "GlobalEvent",
        back_populates="owner",
        cascade="all, delete-orphan",
    )
    global_organizations: Mapped[list["GlobalOrganization"]] = relationship(
        "GlobalOrganization",
        back_populates="owner",
        cascade="all, delete-orphan",
    )
    global_artifacts: Mapped[list["GlobalArtifact"]] = relationship(
        "GlobalArtifact",
        back_populates="owner",
        cascade="all, delete-orphan",
    )
    story_graph_nodes: Mapped[list["StoryGraphNode"]] = relationship(
        "StoryGraphNode",
        back_populates="owner",
        cascade="all, delete-orphan",
    )
    story_graph_edges: Mapped[list["StoryGraphEdge"]] = relationship(
        "StoryGraphEdge",
        back_populates="owner",
        cascade="all, delete-orphan",
    )
    character_state_snapshots: Mapped[list["CharacterStateSnapshot"]] = relationship(
        "CharacterStateSnapshot",
        back_populates="owner",
        cascade="all, delete-orphan",
    )
    novel_imports: Mapped[list["NovelImport"]] = relationship(
        "NovelImport",
        back_populates="user",
        cascade="all, delete-orphan",
    )
