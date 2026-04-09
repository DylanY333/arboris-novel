from __future__ import annotations

"""
基于 libsql 的向量检索服务，封装章节内容的存储与查询。

本文件中的注释均使用中文，便于团队成员快速理解 RAG 相关逻辑。
"""

import asyncio
import hashlib
import json
import logging
import math
import sqlite3
from array import array
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple, Union, Literal, overload, Set

from ..core.config import settings

try:  # noqa: SIM105 - 明确区分依赖缺失的情况
    import libsql_client
except ImportError:  # pragma: no cover - 在未安装依赖时提供友好提示
    libsql_client = None  # type: ignore[assignment]

logger = logging.getLogger(__name__)

DEFAULT_PROJECT_ID = "default"
DEFAULT_HYBRID_ALPHA = 0.85
DEFAULT_HYBRID_BETA = 0.15


@dataclass
class RagStoredChunk:
    """標準 RAG v2 向量庫的存儲結構。"""

    id: str
    text: str
    embedding: List[float]
    project_id: Optional[str] = None
    novel_id: Optional[str] = None
    source: Optional[str] = None
    chunk_id: Optional[str] = None
    metadata: Dict[str, Any] = None
    hash: Optional[str] = None


@dataclass
class RagSearchHit:
    document_id: str
    text: str
    score: float
    vector_score: float
    keyword_score: float
    project_id: Optional[str] = None
    novel_id: Optional[str] = None
    chunk_id: Optional[str] = None
    metadata: Dict[str, Any] = None


@dataclass
class RetrievedChunk:
    """向量检索得到的剧情片段。"""

    content: str
    chapter_number: int
    chapter_title: Optional[str]
    score: float
    metadata: Dict[str, Any]


@dataclass
class RetrievedSummary:
    """向量检索得到的章节摘要。"""

    chapter_number: int
    title: str
    summary: str
    score: float


class VectorStoreService:
    """向量存儲層，同時兼容現有 libsql 表與 RAG v2 SQLite 表。"""

    def __init__(self, db_path: Optional[str] = None) -> None:
        # RAG v2 SQLite backend（始終可用）
        self._rag_db_path = self._resolve_rag_db_path(db_path)
        self._rag_conn: Optional[sqlite3.Connection] = None
        self._rag_schema_ready = False
        self._rag_lock = asyncio.Lock()

        # 兼容既有 libsql 客戶端功能（故事生成等仍可使用）
        self._client = None
        self._schema_ready = True
        self._vector_schema_ready = True
        if settings.vector_store_enabled:
            if libsql_client is None:  # pragma: no cover - 运行环境缺少依赖
                raise RuntimeError("缺少 libsql-client 依赖，请先在环境中安装。")

            url = settings.vector_db_url
            if url and url.startswith("file:"):
                path_part = url.split("file:", 1)[1]
                resolved = Path(path_part).expanduser().resolve()
                resolved.parent.mkdir(parents=True, exist_ok=True)
                url = f"file:{resolved}"
                logger.info("向量库使用本地文件: %s", resolved)

            try:
                logger.info("初始化 libsql 客户端: url=%s", url)
                self._client = libsql_client.create_client(
                    url=url,
                    auth_token=settings.vector_db_auth_token,
                )
            except Exception as exc:  # pragma: no cover - 连接异常仅打印日志
                logger.error("初始化 libsql 客户端失败: %s", exc)
                self._client = None
                self._schema_ready = True
            else:
                self._schema_ready = False
                logger.info("libsql 客户端初始化成功，等待建表。")
            # 單獨管理 vector_index 表
            self._vector_schema_ready = False

    async def ensure_schema(self) -> None:
        """初始化向量表结构，保证系统首次运行即可使用。"""
        if not self._client or self._schema_ready:
            return

        statements = [
            """
            CREATE TABLE IF NOT EXISTS rag_chunks (
                id TEXT PRIMARY KEY,
                project_id TEXT NOT NULL,
                chapter_number INTEGER NOT NULL,
                chunk_index INTEGER NOT NULL,
                chapter_title TEXT,
                content TEXT NOT NULL,
                embedding BLOB NOT NULL,
                metadata TEXT,
                created_at INTEGER DEFAULT (unixepoch())
            )
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_rag_chunks_project
            ON rag_chunks(project_id, chapter_number)
            """,
            """
            CREATE TABLE IF NOT EXISTS rag_summaries (
                id TEXT PRIMARY KEY,
                project_id TEXT NOT NULL,
                chapter_number INTEGER NOT NULL,
                title TEXT NOT NULL,
                summary TEXT NOT NULL,
                embedding BLOB NOT NULL,
                created_at INTEGER DEFAULT (unixepoch())
            )
            """,
            """
            CREATE INDEX IF NOT EXISTS idx_rag_summaries_project
            ON rag_summaries(project_id, chapter_number)
            """,
        ]

        try:
            for sql in statements:
                await self._client.execute(sql)  # type: ignore[union-attr]
            logger.info("已确保向量库表结构存在。")
        except Exception as exc:  # pragma: no cover - 初始化失败时记录日志
            logger.error("创建向量库表结构失败: %s", exc)
        else:
            self._schema_ready = True
        # 同步確保 vector_index 表存在
        await self.ensure_vector_index_schema()

    async def ensure_vector_index_schema(self) -> None:
        if not self._client or self._vector_schema_ready:
            return
        stmt = """
        CREATE TABLE IF NOT EXISTS vector_index (
            id TEXT PRIMARY KEY,
            text TEXT,
            embedding TEXT,
            category TEXT,
            tags TEXT,
            source_path TEXT,
            metadata TEXT
        )
        """
        try:
            await self._client.execute(stmt)  # type: ignore[union-attr]
            self._vector_schema_ready = True
        except Exception as exc:  # pragma: no cover
            logger.error("創建 vector_index 表失敗: %s", exc)

    def _resolve_rag_db_path(self, override: Optional[str]) -> Path:
        if override:
            path = Path(override)
        else:
            url = settings.vector_db_url or "file:./storage/rag_vectors.db"
            if url.startswith("file:"):
                path = Path(url.split("file:", 1)[1])
            else:
                path = Path(url)
        project_root = Path(__file__).resolve().parents[2]
        if not path.is_absolute():
            path = (project_root / path).resolve()
        path.parent.mkdir(parents=True, exist_ok=True)
        return path

    def _get_rag_conn(self) -> sqlite3.Connection:
        if self._rag_conn is None:
            self._rag_conn = sqlite3.connect(self._rag_db_path, check_same_thread=False)
            self._rag_conn.row_factory = sqlite3.Row
        return self._rag_conn

    # NS-RAG-010-TEST: 測試輔助，暴露原始連線以便準備特定測試數據。
    def get_rag_conn_for_tests(self) -> sqlite3.Connection:
        return self._get_rag_conn()

    async def ensure_rag_schema(self) -> None:
        if self._rag_schema_ready:
            return
        async with self._rag_lock:
            if self._rag_schema_ready:
                return
            conn = self._get_rag_conn()
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS rag_documents (
                    id TEXT PRIMARY KEY,
                    project_id TEXT,
                    novel_id TEXT,
                    source TEXT,
                    chunk_id TEXT,
                    text TEXT NOT NULL,
                    embedding TEXT NOT NULL,
                    metadata_json TEXT,
                    hash TEXT,
                    created_at TEXT DEFAULT (datetime('now')),
                    updated_at TEXT DEFAULT (datetime('now'))
                );
                CREATE INDEX IF NOT EXISTS idx_rag_documents_project ON rag_documents(project_id);
                CREATE INDEX IF NOT EXISTS idx_rag_documents_project_novel ON rag_documents(project_id, novel_id);
                CREATE INDEX IF NOT EXISTS idx_rag_documents_hash ON rag_documents(hash);
                """
            )
            self._ensure_rag_columns(conn)
            conn.commit()
            self._rag_schema_ready = True

    def _ensure_rag_columns(self, conn: sqlite3.Connection) -> None:
        """向後兼容：舊表缺少 project_id/novel_id 時動態補欄位與索引。"""
        cur = conn.execute("PRAGMA table_info(rag_documents)")
        columns = {row["name"] for row in cur.fetchall()}
        if "project_id" not in columns:
            conn.execute("ALTER TABLE rag_documents ADD COLUMN project_id TEXT")
        if "novel_id" not in columns:
            conn.execute("ALTER TABLE rag_documents ADD COLUMN novel_id TEXT")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_rag_documents_project ON rag_documents(project_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_rag_documents_project_novel ON rag_documents(project_id, novel_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_rag_documents_hash ON rag_documents(hash)")

    @staticmethod
    def _compute_chunk_hash(text: str, metadata: Optional[Dict[str, Any]]) -> str:
        base = text + json.dumps(metadata or {}, ensure_ascii=False, sort_keys=True)
        return hashlib.sha256(base.encode("utf-8")).hexdigest()

    @staticmethod
    def _deserialize_embedding(raw: Any) -> List[float]:
        if raw is None:
            return []
        if isinstance(raw, (bytes, bytearray)):
            raw = raw.decode("utf-8")
        if isinstance(raw, str):
            try:
                return [float(x) for x in json.loads(raw)]
            except Exception:
                return []
        return list(raw) if isinstance(raw, (list, tuple)) else []

    @staticmethod
    def _deserialize_metadata(raw: Any) -> Dict[str, Any]:
        if not raw:
            return {}
        if isinstance(raw, dict):
            return raw
        if isinstance(raw, (bytes, bytearray)):
            raw = raw.decode("utf-8")
        if isinstance(raw, str):
            try:
                parsed = json.loads(raw)
                return parsed if isinstance(parsed, dict) else {}
            except Exception:
                return {}
        return {}

    async def upsert_rag_chunks(self, chunks: List[RagStoredChunk]) -> int:
        """將文本片段寫入 RAG v2 SQLite 表，按 id 去重。"""
        if not chunks:
            return 0
        await self.ensure_rag_schema()
        payload = []
        for chunk in chunks:
            metadata = chunk.metadata or {}
            normalized_project_id = chunk.project_id or DEFAULT_PROJECT_ID
            metadata.setdefault("project_id", normalized_project_id)
            if chunk.novel_id:
                metadata.setdefault("novel_id", chunk.novel_id)
            text = chunk.text or ""
            chunk_hash = chunk.hash or self._compute_chunk_hash(text, metadata)
            payload.append(
                (
                    chunk.id,
                    normalized_project_id,
                    chunk.novel_id,
                    chunk.source,
                    chunk.chunk_id,
                    text,
                    json.dumps([float(x) for x in ((chunk.embedding.tolist() if hasattr(chunk.embedding, "tolist") else (chunk.embedding or [])))]),
                    json.dumps(metadata, ensure_ascii=False),
                    chunk_hash,
                )
            )

        def _insert_many(items: List[tuple]) -> None:
            conn = self._get_rag_conn()
            conn.executemany(
                """
                INSERT INTO rag_documents (
                    id, project_id, novel_id, source, chunk_id, text, embedding, metadata_json, hash, created_at, updated_at
                )
                VALUES (
                    ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'), datetime('now')
                )
                ON CONFLICT(id) DO UPDATE SET
                    project_id=excluded.project_id,
                    novel_id=excluded.novel_id,
                    source=excluded.source,
                    chunk_id=excluded.chunk_id,
                    text=excluded.text,
                    embedding=excluded.embedding,
                    metadata_json=excluded.metadata_json,
                    hash=excluded.hash,
                    updated_at=datetime('now')
                """,
                items,
            )
            conn.commit()

        await asyncio.to_thread(_insert_many, payload)
        return len(payload)

    @overload
    async def search_rag(
        self,
        *,
        query_embedding: Sequence[float],
        project_id: Optional[str] = None,
        novel_id: Optional[str] = None,
        top_k: int = 10,
        min_score: float = 0.0,
        keyword: Optional[str] = None,
        return_total: Literal[False] = False,
        worldbook_filters: Optional[Dict[str, Any]] = None,
        worldbook_hints: Optional[Dict[str, Any]] = None,
    ) -> List[RagSearchHit]:
        ...

    @overload
    async def search_rag(
        self,
        *,
        query_embedding: Sequence[float],
        project_id: Optional[str] = None,
        novel_id: Optional[str] = None,
        top_k: int = 10,
        min_score: float = 0.0,
        keyword: Optional[str] = None,
        return_total: Literal[True],
        worldbook_filters: Optional[Dict[str, Any]] = None,
        worldbook_hints: Optional[Dict[str, Any]] = None,
    ) -> Tuple[List[RagSearchHit], int]:
        ...

    async def search_rag(
        self,
        *,
        query_embedding: Sequence[float],
        project_id: Optional[str] = None,
        novel_id: Optional[str] = None,
        top_k: int = 10,
        min_score: float = 0.0,
        keyword: Optional[str] = None,
        return_total: bool = False,
        worldbook_filters: Optional[Dict[str, Any]] = None,
        worldbook_hints: Optional[Dict[str, Any]] = None,
    ) -> Union[List[RagSearchHit], Tuple[List[RagSearchHit], int]]:
        """以余弦相似度 + 關鍵詞信號搜尋 RAG v2 SQLite 表。"""
        if not query_embedding:
            return []
        await self.ensure_rag_schema()
        normalized_project_id = project_id or DEFAULT_PROJECT_ID
        include_null_project = normalized_project_id == DEFAULT_PROJECT_ID
        wb_filters = self._normalize_worldbook_filters(worldbook_filters)
        wb_hints = self._normalize_worldbook_filters(worldbook_hints)

        def _fetch_rows() -> List[sqlite3.Row]:
            conn = self._get_rag_conn()
            clauses = ["(project_id = ?" + (" OR project_id IS NULL" if include_null_project else "") + ")"]
            params: List[Any] = [normalized_project_id]
            if novel_id is not None:
                clauses.append("novel_id = ?")
                params.append(novel_id)
            sql = "SELECT * FROM rag_documents WHERE " + " AND ".join(clauses)
            cur = conn.execute(sql, params)
            return cur.fetchall()

        rows = await asyncio.to_thread(_fetch_rows)
        if not rows:
            return []

        keyword_tokens = self._tokenize(keyword or "")
        hits: List[RagSearchHit] = []
        for row in rows:
            embedding = self._deserialize_embedding(row["embedding"])
            vector_score = self._cosine_safe(query_embedding, embedding)
            keyword_score = 0.0
            if keyword_tokens:
                keyword_score = self._keyword_overlap_score(
                    keyword_tokens,
                    row["text"],
                    row["source"] if "source" in row.keys() else None,
                    None,
                )
            total = self.compute_hybrid_score(
                vector_score,
                keyword_score,
                has_keyword=bool(keyword_tokens),
            )
            if total < min_score:
                continue
            metadata = self._deserialize_metadata(row["metadata_json"])
            if wb_filters and not self._match_worldbook_filters(metadata, wb_filters):
                continue
            hits.append(
                RagSearchHit(
                    document_id=row["id"],
                    project_id=row["project_id"] or DEFAULT_PROJECT_ID,
                    novel_id=row["novel_id"] if "novel_id" in row.keys() else None,
                    text=row["text"],
                    score=total,
                    vector_score=vector_score,
                    keyword_score=keyword_score,
                    chunk_id=row["chunk_id"],
                    metadata=metadata,
                )
            )

        if wb_hints:
            hits.sort(
                key=lambda h: (h.score, self._worldbook_hint_priority(h.metadata, wb_hints)),
                reverse=True,
            )
        else:
            hits.sort(key=lambda h: h.score, reverse=True)
        limited_hits = hits[: max(top_k, 0)]
        if return_total:
            return limited_hits, len(hits)
        return limited_hits

    @staticmethod
    def _coerce_str_set(raw: Any) -> Set[str]:
        if raw is None:
            return set()
        if isinstance(raw, (list, tuple, set)):
            return {str(item) for item in raw if item is not None and str(item)}
        return {str(raw)} if str(raw) else set()

    def _normalize_worldbook_filters(self, raw: Optional[Dict[str, Any]]) -> Dict[str, Set[str]]:
        if not raw:
            return {}
        normalized: Dict[str, Set[str]] = {}
        for key in ("entity_ids", "character_ids", "location_ids", "faction_ids", "item_ids", "tags", "relation_types"):
            values = raw.get(key)
            coerced = self._coerce_str_set(values)
            if coerced:
                normalized[key] = coerced
        return normalized

    def _metadata_worldbook_sets(self, metadata: Optional[Dict[str, Any]]) -> Dict[str, Set[str]]:
        meta = metadata or {}
        relation_types = self._coerce_str_set(meta.get("worldbook_relation_types") or meta.get("relation_types"))
        if not relation_types:
            for rel in meta.get("worldbook_relations") or meta.get("relations") or []:
                if isinstance(rel, dict):
                    rel_type = rel.get("relation_type") or rel.get("type")
                    if rel_type:
                        relation_types.add(str(rel_type))
        return {
            "entity_ids": self._coerce_str_set(meta.get("worldbook_entity_ids") or meta.get("entity_ids")),
            "character_ids": self._coerce_str_set(meta.get("worldbook_involves_characters")),
            "location_ids": self._coerce_str_set(meta.get("worldbook_involves_locations")),
            "faction_ids": self._coerce_str_set(meta.get("worldbook_involves_factions")),
            "item_ids": self._coerce_str_set(meta.get("worldbook_involves_items")),
            "tags": self._coerce_str_set(meta.get("worldbook_tags") or meta.get("tags")),
            "relation_types": relation_types,
        }

    def _match_worldbook_filters(self, metadata: Optional[Dict[str, Any]], filters: Dict[str, Set[str]]) -> bool:
        if not filters:
            return True
        meta_sets = self._metadata_worldbook_sets(metadata)
        for key, expected in filters.items():
            if expected and not (meta_sets.get(key, set()) & expected):
                return False
        return True

    def _worldbook_hint_priority(self, metadata: Optional[Dict[str, Any]], hints: Dict[str, Set[str]]) -> int:
        if not hints:
            return 0
        meta_sets = self._metadata_worldbook_sets(metadata)
        score = 0
        for key, expected in hints.items():
            if not expected:
                continue
            score += len(meta_sets.get(key, set()) & expected)
        return score

    async def get_rag_stats(self) -> Dict[str, Any]:
        await self.ensure_rag_schema()

        def _count_rows() -> int:
            conn = self._get_rag_conn()
            cur = conn.execute("SELECT COUNT(*) AS c FROM rag_documents")
            row = cur.fetchone()
            return int(row["c"]) if row else 0

        rows = await asyncio.to_thread(_count_rows)
        size = self._rag_db_path.stat().st_size if self._rag_db_path.exists() else 0
        return {"rows": rows, "size_bytes": size, "path": str(self._rag_db_path)}

    async def get_rag_index_summary(self, project_id: Optional[str] = None) -> Dict[str, Any]:
        """返回索引概況：總行數、檔案大小與各 project 分佈。若提供 project_id，返回該 partition 摘要。"""
        await self.ensure_rag_schema()
        normalized_project_id = project_id or None

        def _query() -> Dict[str, Any]:
            conn = self._get_rag_conn()
            size_bytes = self._rag_db_path.stat().st_size if self._rag_db_path.exists() else 0

            if normalized_project_id:
                include_null = normalized_project_id == DEFAULT_PROJECT_ID
                clause = "(project_id = ?"
                params: List[Any] = [normalized_project_id]
                if include_null:
                    clause += " OR project_id IS NULL"
                clause += ")"
                cur = conn.execute(f"SELECT COUNT(*) AS c FROM rag_documents WHERE {clause}", params)
                row = cur.fetchone()
                total_rows = int(row["c"]) if row else 0
                return {
                    "total_rows": total_rows,
                    "size_bytes": size_bytes,
                    "path": str(self._rag_db_path),
                    "by_project": [
                        {"project_id": normalized_project_id, "rows": total_rows},
                    ],
                }

            cur_total = conn.execute("SELECT COUNT(*) AS c FROM rag_documents")
            total_row = cur_total.fetchone()
            total_rows = int(total_row["c"]) if total_row else 0

            cur_proj = conn.execute("SELECT project_id, COUNT(*) AS rows FROM rag_documents GROUP BY project_id")
            by_project: List[Dict[str, Any]] = []
            for row in cur_proj.fetchall():
                by_project.append(
                    {
                        "project_id": row["project_id"] or DEFAULT_PROJECT_ID,
                        "rows": int(row["rows"] or 0),
                    }
                )

            return {
                "total_rows": total_rows,
                "size_bytes": size_bytes,
                "path": str(self._rag_db_path),
                "by_project": by_project,
            }

        return await asyncio.to_thread(_query)

    async def get_project_index_summary(self, project_id: str, novel_id: Optional[str] = None) -> Dict[str, Any]:
        """僅針對單一 project（可選 novel）返回行數。"""
        if not project_id:
            raise ValueError("project_id is required")
        await self.ensure_rag_schema()
        normalized_project_id = project_id or DEFAULT_PROJECT_ID
        include_null = normalized_project_id == DEFAULT_PROJECT_ID

        def _query() -> Dict[str, Any]:
            conn = self._get_rag_conn()
            clauses = ["(project_id = ?" + (" OR project_id IS NULL" if include_null else "") + ")"]
            params: List[Any] = [normalized_project_id]
            if novel_id is not None:
                clauses.append("novel_id = ?")
                params.append(novel_id)
            where_sql = " WHERE " + " AND ".join(clauses)
            cur = conn.execute(f"SELECT COUNT(*) AS c FROM rag_documents{where_sql}", params)
            row = cur.fetchone()
            total_rows = int(row["c"]) if row else 0

            cur_novel = conn.execute(
                f"SELECT novel_id, COUNT(*) AS rows FROM rag_documents{where_sql} GROUP BY novel_id",
                params,
            )
            by_novel: List[Dict[str, Any]] = []
            for r in cur_novel.fetchall():
                by_novel.append({"novel_id": r["novel_id"], "rows": int(r["rows"] or 0)})
            return {
                "project_id": normalized_project_id,
                "novel_id": novel_id,
                "rows": total_rows,
                "by_novel": by_novel,
            }

        return await asyncio.to_thread(_query)

    async def list_projects(self) -> List[str]:
        """列出所有已寫入的 project id，將 NULL 映射為預設分區。"""
        await self.ensure_rag_schema()

        def _query() -> List[str]:
            conn = self._get_rag_conn()
            cur = conn.execute("SELECT DISTINCT project_id FROM rag_documents")
            projects: List[str] = []
            for row in cur.fetchall():
                pid = row["project_id"] or DEFAULT_PROJECT_ID
                projects.append(pid)
            return sorted(set(projects))

        return await asyncio.to_thread(_query)

    async def clear_rag_index(self, project_id: Optional[str], novel_id: Optional[str] = None) -> int:
        """
        清除指定 project 的向量資料。
        安全策略：要求提供 project_id；若未提供則拒絕，避免誤刪全部。
        """
        if not project_id:
            raise ValueError("project_id is required to clear index")
        await self.ensure_rag_schema()
        normalized_project_id = project_id or DEFAULT_PROJECT_ID
        include_null = normalized_project_id == DEFAULT_PROJECT_ID

        def _delete() -> int:
            conn = self._get_rag_conn()
            clauses = ["(project_id = ?" + (" OR project_id IS NULL" if include_null else "") + ")"]
            params: List[Any] = [normalized_project_id]
            if novel_id is not None:
                clauses.append("novel_id = ?")
                params.append(novel_id)
            sql = "DELETE FROM rag_documents WHERE " + " AND ".join(clauses)
            cur = conn.execute(sql, params)
            conn.commit()
            return cur.rowcount if cur else 0

        return await asyncio.to_thread(_delete)

    async def upsert_vector(
        self,
        *,
        id: str,
        text: str,
        embedding: Sequence[float],
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
        source_path: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None,
    ) -> None:
        """
        將向量寫入 vector_index 表；若存在則更新。
        """
        if not self._client:
            logger.warning("vector store 未初始化，跳過 upsert。")
            return
        await self.ensure_vector_index_schema()
        tags_str = ",".join(tags or [])
        payload = {
            "id": id,
            "text": text,
            "embedding": json.dumps(list(embedding)),
            "category": category,
            "tags": tags_str,
            "source_path": source_path,
            "metadata": json.dumps(metadata or {}),
        }
        sql = """
        INSERT INTO vector_index (id, text, embedding, category, tags, source_path, metadata)
        VALUES (:id, :text, :embedding, :category, :tags, :source_path, :metadata)
        ON CONFLICT(id) DO UPDATE SET
          text=excluded.text,
          embedding=excluded.embedding,
          category=excluded.category,
          tags=excluded.tags,
          source_path=excluded.source_path,
          metadata=excluded.metadata
        """
        try:
            await self._client.execute(sql, payload)  # type: ignore[union-attr]
        except Exception as exc:  # pragma: no cover
            logger.warning("upsert_vector 失敗: %s", exc)

    async def query_vectors(
        self,
        *,
        query_embedding: Sequence[float],
        query_text: str,
        top_k: int = 5,
        category: Optional[str] = None,
        tags: Optional[List[str]] = None,
    ) -> List[Dict[str, Any]]:
        """
        混合分數：0.7 * vector_score + 0.3 * keyword_score
        """
        if not self._client:
            return []
        await self.ensure_vector_index_schema()
        sql = "SELECT id, text, embedding, category, tags, source_path, metadata FROM vector_index"
        params: Dict[str, Any] = {}
        filters: List[str] = []
        if category:
            filters.append("category = :category")
            params["category"] = category
        if filters:
            sql += " WHERE " + " AND ".join(filters)
        try:
            result = await self._client.execute(sql, params)  # type: ignore[union-attr]
            rows = list(self._iter_rows(result))
        except Exception as exc:  # pragma: no cover
            logger.warning("query_vectors 失敗，返回空結果: %s", exc)
            return []

        if not rows:
            return []

        q_tokens = self._tokenize(query_text)
        results: List[Dict[str, Any]] = []
        for row in rows:
            text = row.get("text") or ""
            try:
                emb = json.loads(row.get("embedding") or "[]")
            except Exception:
                emb = []
            vector_score = self._cosine_safe(query_embedding, emb)
            keyword_score = self._keyword_overlap_score(q_tokens, text, row.get("category"), row.get("tags"))
            total_score = 0.7 * vector_score + 0.3 * keyword_score
            if tags:
                stored_tags = (row.get("tags") or "").split(",") if row.get("tags") else []
                if not any(t.lower() in [st.lower() for st in stored_tags] for t in tags):
                    continue
            results.append(
                {
                    "id": row.get("id"),
                    "text": text,
                    "total_score": total_score,
                    "vector_score": vector_score,
                    "keyword_score": keyword_score,
                    "category": row.get("category"),
                    "tags": (row.get("tags") or "").split(",") if row.get("tags") else [],
                    "source_path": row.get("source_path"),
                    "metadata": self._parse_metadata(row.get("metadata")),
                }
            )
        results.sort(key=lambda x: x.get("total_score", 0), reverse=True)
        return results[: max(top_k, 0)]

    async def query_chunks(
        self,
        *,
        project_id: str,
        embedding: Sequence[float],
        top_k: Optional[int] = None,
    ) -> List[RetrievedChunk]:
        """根据查询向量检索剧情片段，结果已按相似度排序。"""
        if not self._client or not embedding:
            return []

        await self.ensure_schema()
        top_k = top_k or settings.vector_top_k_chunks
        if top_k <= 0:
            return []

        blob = self._to_f32_blob(embedding)
        sql = """
        SELECT
            content,
            chapter_number,
            chapter_title,
            COALESCE(metadata, '{}') AS metadata,
            vector_distance_cosine(embedding, :query) AS distance
        FROM rag_chunks
        WHERE project_id = :project_id
        ORDER BY distance ASC
        LIMIT :limit
        """
        try:
            result = await self._client.execute(  # type: ignore[union-attr]
                sql,
                {
                    "project_id": project_id,
                    "query": blob,
                    "limit": top_k,
                },
            )
        except Exception as exc:  # pragma: no cover - 查询异常时仅记录
            if "no such function: vector_distance_cosine" in str(exc).lower():
                logger.warning("向量库缺少 vector_distance_cosine 函数，回退至应用层相似度计算。")
                return await self._query_chunks_with_python_similarity(
                    project_id=project_id,
                    embedding=embedding,
                    top_k=top_k,
                )
            logger.warning("向量检索剧情片段失败: %s", exc)
            return []

        items: List[RetrievedChunk] = []
        for row in self._iter_rows(result):
            items.append(
                RetrievedChunk(
                    content=row.get("content", ""),
                    chapter_number=row.get("chapter_number", 0),
                    chapter_title=row.get("chapter_title"),
                    score=row.get("distance", 0.0),
                    metadata=self._parse_metadata(row.get("metadata")),
                )
            )
        return items

    async def query_summaries(
        self,
        *,
        project_id: str,
        embedding: Sequence[float],
        top_k: Optional[int] = None,
    ) -> List[RetrievedSummary]:
        """根据查询向量检索章节摘要列表。"""
        if not self._client or not embedding:
            return []

        await self.ensure_schema()
        top_k = top_k or settings.vector_top_k_summaries
        if top_k <= 0:
            return []

        blob = self._to_f32_blob(embedding)
        sql = """
        SELECT
            chapter_number,
            title,
            summary,
            vector_distance_cosine(embedding, :query) AS distance
        FROM rag_summaries
        WHERE project_id = :project_id
        ORDER BY distance ASC
        LIMIT :limit
        """
        try:
            result = await self._client.execute(  # type: ignore[union-attr]
                sql,
                {
                    "project_id": project_id,
                    "query": blob,
                    "limit": top_k,
                },
            )
        except Exception as exc:  # pragma: no cover - 查询异常时仅记录
            if "no such function: vector_distance_cosine" in str(exc).lower():
                logger.warning("向量库缺少 vector_distance_cosine 函数，回退至应用层相似度计算。")
                return await self._query_summaries_with_python_similarity(
                    project_id=project_id,
                    embedding=embedding,
                    top_k=top_k,
                )
            logger.warning("向量检索章节摘要失败: %s", exc)
            return []

        items: List[RetrievedSummary] = []
        for row in self._iter_rows(result):
            items.append(
                RetrievedSummary(
                    chapter_number=row.get("chapter_number", 0),
                    title=row.get("title", ""),
                    summary=row.get("summary", ""),
                    score=row.get("distance", 0.0),
                )
            )
        return items

    async def upsert_chunks(
        self,
        *,
        records: Optional[Iterable[Dict[str, Any]]] = None,
        chunks: Optional[List[RagStoredChunk]] = None,
    ) -> Optional[int]:
        """
        批量写入章节片段（旧流程）或 RAG v2 片段（records=None, chunks=...）。
        返回寫入數量（僅 RAG v2 路徑），兼容舊接口返回 None。
        """
        if chunks is not None:
            return await self.upsert_rag_chunks(chunks)

        if not records:
            return None
        if not self._client:
            return None

        await self.ensure_schema()
        sql = """
        INSERT INTO rag_chunks (
            id,
            project_id,
            chapter_number,
            chunk_index,
            chapter_title,
            content,
            embedding,
            metadata
        ) VALUES (
            :id,
            :project_id,
            :chapter_number,
            :chunk_index,
            :chapter_title,
            :content,
            :embedding,
            :metadata
        )
        ON CONFLICT(id) DO UPDATE SET
            content=excluded.content,
            embedding=excluded.embedding,
            metadata=excluded.metadata,
            chapter_title=excluded.chapter_title
        """
        payload = []
        for item in records:
            embedding = item.get("embedding", [])
            payload.append(
                {
                    **item,
                    "embedding": self._to_f32_blob(embedding),
                    "metadata": json.dumps(item.get("metadata") or {}, ensure_ascii=False),
                }
            )

        if not payload:
            return None

        for item in payload:
            try:
                await self._client.execute(sql, item)  # type: ignore[union-attr]
            except Exception as exc:  # pragma: no cover - 单条写入失败时记录日志
                logger.error("写入 rag_chunks 失败: %s", exc)
            else:
                logger.debug(
                    "已写入章节片段: project=%s chapter=%s chunk=%s",
                    item.get("project_id"),
                    item.get("chapter_number"),
                    item.get("chunk_index"),
                )
        return None

    async def upsert_summaries(
        self,
        *,
        records: Iterable[Dict[str, Any]],
    ) -> None:
        """同步章节摘要向量，供摘要层检索使用。"""
        if not self._client:
            return

        await self.ensure_schema()
        sql = """
        INSERT INTO rag_summaries (
            id,
            project_id,
            chapter_number,
            title,
            summary,
            embedding
        ) VALUES (
            :id,
            :project_id,
            :chapter_number,
            :title,
            :summary,
            :embedding
        )
        ON CONFLICT(id) DO UPDATE SET
            summary=excluded.summary,
            embedding=excluded.embedding,
            title=excluded.title
        """

        payload = []
        for item in records:
            embedding = item.get("embedding", [])
            payload.append(
                {
                    **item,
                    "embedding": self._to_f32_blob(embedding),
                }
            )

        if not payload:
            return

        for item in payload:
            try:
                await self._client.execute(sql, item)  # type: ignore[union-attr]
            except Exception as exc:  # pragma: no cover - 单条写入失败时记录日志
                logger.error("写入 rag_summaries 失败: %s", exc)
            else:
                logger.debug(
                    "已写入章节摘要: project=%s chapter=%s",
                    item.get("project_id"),
                    item.get("chapter_number"),
                )

    async def delete_by_chapters(self, project_id: str, chapter_numbers: Sequence[int]) -> None:
        """根据章节编号批量删除对应的上下文数据。"""
        if not self._client or not chapter_numbers:
            return

        await self.ensure_schema()
        placeholders = ",".join(":chapter_" + str(idx) for idx in range(len(chapter_numbers)))
        params = {
            "project_id": project_id,
            **{f"chapter_{idx}": number for idx, number in enumerate(chapter_numbers)},
        }
        chunk_sql = f"""
        DELETE FROM rag_chunks
        WHERE project_id = :project_id
          AND chapter_number IN ({placeholders})
        """
        summary_sql = f"""
        DELETE FROM rag_summaries
        WHERE project_id = :project_id
          AND chapter_number IN ({placeholders})
        """
        try:
            await self._client.execute(chunk_sql, params)  # type: ignore[union-attr]
            await self._client.execute(summary_sql, params)  # type: ignore[union-attr]
            logger.info(
                "已删除章节向量: project=%s chapters=%s",
                project_id,
                list(chapter_numbers),
            )
        except Exception as exc:  # pragma: no cover - 删除失败时记录日志
            logger.error("删除章节向量失败: project=%s chapters=%s error=%s", project_id, chapter_numbers, exc)

    @staticmethod
    def _to_f32_blob(embedding: Sequence[float]) -> bytes:
        """将向量浮点列表编码为 libsql 可识别的 float32 二进制。"""
        return array("f", embedding).tobytes()

    @staticmethod
    def _from_f32_blob(blob: Any) -> List[float]:
        """将数据库中的 BLOB 解码为浮点列表。"""
        if not blob:
            return []
        if isinstance(blob, memoryview):
            blob = blob.tobytes()
        data = array("f")
        data.frombytes(bytes(blob))
        return list(data)

    @staticmethod
    def _cosine_distance(vec_a: Sequence[float], vec_b: Sequence[float]) -> float:
        """计算余弦距离（1 - similarity），避免除零。"""
        if not vec_a or not vec_b:
            return 1.0
        dot = sum(a * b for a, b in zip(vec_a, vec_b))
        norm_a = math.sqrt(sum(a * a for a in vec_a))
        norm_b = math.sqrt(sum(b * b for b in vec_b))
        if norm_a == 0 or norm_b == 0:
            return 1.0
        similarity = dot / (norm_a * norm_b)
        return 1.0 - similarity

    async def _query_chunks_with_python_similarity(
        self,
        *,
        project_id: str,
        embedding: Sequence[float],
        top_k: int,
    ) -> List[RetrievedChunk]:
        sql = """
        SELECT
            content,
            chapter_number,
            chapter_title,
            COALESCE(metadata, '{}') AS metadata,
            embedding
        FROM rag_chunks
        WHERE project_id = :project_id
        """
        result = await self._client.execute(sql, {"project_id": project_id})  # type: ignore[union-attr]
        scored: List[RetrievedChunk] = []
        for row in self._iter_rows(result):
            stored_embedding = self._from_f32_blob(row.get("embedding"))
            distance = self._cosine_distance(embedding, stored_embedding)
            scored.append(
                RetrievedChunk(
                    content=row.get("content", ""),
                    chapter_number=row.get("chapter_number", 0),
                    chapter_title=row.get("chapter_title"),
                    score=distance,
                    metadata=self._parse_metadata(row.get("metadata")),
                )
            )
        scored.sort(key=lambda item: item.score)
        return scored[:top_k]

    async def _query_summaries_with_python_similarity(
        self,
        *,
        project_id: str,
        embedding: Sequence[float],
        top_k: int,
    ) -> List[RetrievedSummary]:
        sql = """
        SELECT
            chapter_number,
            title,
            summary,
            embedding
        FROM rag_summaries
        WHERE project_id = :project_id
        """
        result = await self._client.execute(sql, {"project_id": project_id})  # type: ignore[union-attr]
        scored: List[RetrievedSummary] = []
        for row in self._iter_rows(result):
            stored_embedding = self._from_f32_blob(row.get("embedding"))
            distance = self._cosine_distance(embedding, stored_embedding)
            scored.append(
                RetrievedSummary(
                    chapter_number=row.get("chapter_number", 0),
                    title=row.get("title", ""),
                    summary=row.get("summary", ""),
                    score=distance,
                )
            )
        scored.sort(key=lambda item: item.score)
        return scored[:top_k]

    @staticmethod
    def _parse_metadata(raw: Any) -> Dict[str, Any]:
        """解析存储的 JSON 文本，确保输出为 dict。"""
        if not raw:
            return {}
        if isinstance(raw, dict):
            return raw
        if isinstance(raw, (bytes, bytearray)):
            raw = raw.decode("utf-8")
        if isinstance(raw, str):
            try:
                parsed = json.loads(raw)
                return parsed if isinstance(parsed, dict) else {}
            except json.JSONDecodeError:
                return {}
        return {}

    @staticmethod
    def _iter_rows(result: Any) -> Iterable[Dict[str, Any]]:
        """统一处理 libsql 返回的行数据，确保以 dict 形式迭代。"""
        rows = getattr(result, "rows", None)
        if rows is None:
            rows = result
        if not rows:
            return []
        normalized: List[Dict[str, Any]] = []
        for row in rows:
            if isinstance(row, dict):
                normalized.append(row)
            elif hasattr(row, "_asdict"):
                normalized.append(row._asdict())  # type: ignore[attr-defined]
            else:
                try:
                    normalized.append(dict(row))
                except Exception:  # pragma: no cover - 无法转换时跳过
                    continue
        return normalized

    @staticmethod
    def _tokenize(text: str) -> List[str]:
        return [t for t in (text or "").lower().replace("\n", " ").split(" ") if t]

    @staticmethod
    def _cosine_safe(a: Sequence[float], b: Sequence[float]) -> float:
        if not a or not b or len(a) != len(b):
            return 0.0
        dot = sum(x * y for x, y in zip(a, b))
        na = math.sqrt(sum(x * x for x in a))
        nb = math.sqrt(sum(y * y for y in b))
        if na == 0 or nb == 0:
            return 0.0
        return dot / (na * nb)

    def compute_hybrid_score(
        self,
        vector_score: float,
        keyword_score: float,
        *,
        has_keyword: bool,
        alpha: float = DEFAULT_HYBRID_ALPHA,
        beta: Optional[float] = None,
    ) -> float:
        if not has_keyword:
            return vector_score
        normalized_alpha = max(0.0, min(alpha, 1.0))
        normalized_beta = beta if beta is not None else max(0.0, 1.0 - normalized_alpha)
        return normalized_alpha * vector_score + normalized_beta * keyword_score

    def tokenize(self, text: str) -> List[str]:
        return self._tokenize(text)

    def keyword_overlap_score(
        self, q_tokens: List[str], text: str, category: Optional[str] = None, tags: Optional[str] = None
    ) -> float:
        return self._keyword_overlap_score(q_tokens, text, category, tags)

    def _keyword_overlap_score(
        self, q_tokens: List[str], text: str, category: Optional[str], tags: Optional[str]
    ) -> float:
        content_tokens = self._tokenize(text)
        if category:
            content_tokens += self._tokenize(category)
        if tags:
            content_tokens += self._tokenize(tags.replace(",", " "))
        if not q_tokens or not content_tokens:
            return 0.0
        overlap = len(set(q_tokens) & set(content_tokens))
        return overlap / max(len(set(q_tokens)), 1)


__all__ = [
    "VectorStoreService",
    "RetrievedChunk",
    "RetrievedSummary",
    "RagStoredChunk",
    "RagSearchHit",
    "DEFAULT_PROJECT_ID",
    "DEFAULT_HYBRID_ALPHA",
    "DEFAULT_HYBRID_BETA",
]
