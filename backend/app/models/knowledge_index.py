from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, Integer as _Integer, JSON, DateTime, String, Text, func, Index
from sqlalchemy.dialects.mysql import LONGTEXT
from sqlalchemy.orm import Mapped, mapped_column

from ..db.base import Base

BIGINT_PK_TYPE = BigInteger().with_variant(_Integer, "sqlite")
LONG_TEXT_TYPE = Text().with_variant(LONGTEXT, "mysql")


class KnowledgeIndexEntry(Base):
    """知識索引條目，記錄分類與元資料，供 RAG/檢索使用。"""

    __tablename__ = "knowledge_index"
    __table_args__ = (
        # MySQL utf8mb4 key length guard: use prefix index for long path columns.
        Index("ix_knowledge_index_source_path", "source_path", mysql_length=512),
        Index(
            "uq_knowledge_source_hash",
            "source_path",
            "hash",
            unique=True,
            mysql_length={"source_path": 512, "hash": 128},
        ),
    )

    id: Mapped[int] = mapped_column(BIGINT_PK_TYPE, primary_key=True, autoincrement=True)
    source_path: Mapped[str] = mapped_column(String(1024), nullable=False)
    category: Mapped[Optional[str]] = mapped_column(String(64), index=True)
    sub_category: Mapped[Optional[str]] = mapped_column(String(64), index=True)
    tags: Mapped[Optional[list]] = mapped_column(JSON)
    hash: Mapped[Optional[str]] = mapped_column(String(128), index=True)
    summary: Mapped[Optional[str]] = mapped_column(LONG_TEXT_TYPE)
    meta: Mapped[Optional[dict]] = mapped_column("metadata_json", JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )
