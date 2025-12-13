from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Literal, Optional, Union
from pydantic import BaseModel, Field


class ContentType(str, Enum):
    TEXT = "text"
    MARKDOWN = "markdown"
    CODE = "code"


class IngestDocument(BaseModel):
    """
    單一待匯入文件的描述。
    - id: 可選文件 id（例如檔名 / 外部系統 id）
    - content: 原始全文
    - content_type: text / markdown / code
    - metadata: 會一併寫入每個 chunk 的 metadata（可包含 tags, path, project_id 等）
    """

    id: Optional[str] = Field(default=None, description="外部文件 ID 或路徑")
    project_id: Optional[str] = Field(default=None, description="索引 partition：project 維度")
    novel_id: Optional[str] = Field(default=None, description="索引 partition：novel 維度（預留）")
    content: str = Field(..., description="文件全文內容")
    content_type: ContentType = Field(
        default=ContentType.TEXT, description="內容類型 text/markdown/code"
    )
    metadata: Dict[str, Any] = Field(
        default_factory=dict, description="文件層級 metadata，會灌入所有 chunk"
    )


class DocumentIngestionReport(BaseModel):
    document_id: Optional[str] = Field(
        default=None, description="對應 IngestDocument.id"
    )
    project_id: Optional[str] = None
    novel_id: Optional[str] = None
    num_chunks: int = 0
    num_embedded: int = 0
    num_from_cache: int = 0
    num_skipped_duplicate: int = 0
    errors: List[str] = Field(default_factory=list)


class IngestionReport(BaseModel):
    """
    一次 ingestion 任務的總體報告。
    """

    project_id: Optional[str] = None
    novel_id: Optional[str] = None
    total_documents: int = 0
    total_chunks: int = 0
    total_embedded: int = 0
    total_from_cache: int = 0
    total_skipped_duplicate: int = 0
    documents: List[DocumentIngestionReport] = Field(default_factory=list)
    success: bool = True
    error: Optional[str] = None


class RAGMetadata(BaseModel):
    category: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    source_path: Optional[str] = None
    entity_ids: List[str] = Field(default_factory=list)
    relations: List[Dict[str, Any]] = Field(default_factory=list)
    involves_characters: List[str] = Field(default_factory=list)
    involves_locations: List[str] = Field(default_factory=list)
    involves_factions: List[str] = Field(default_factory=list)
    involves_items: List[str] = Field(default_factory=list)
    relation_types: List[str] = Field(default_factory=list)
    entity_signals: Dict[str, Any] = Field(default_factory=dict)
    extra: Dict[str, Any] = Field(default_factory=dict)


class RAGChunk(BaseModel):
    id: str
    project_id: Optional[str] = None
    novel_id: Optional[str] = None
    document_id: Optional[str] = None
    chunk_id: Optional[Union[str, int]] = None
    chunk_index: Optional[int] = None
    text: str
    score: float = 0.0
    hybrid_score: float = 0.0
    vector_score: float = 0.0
    keyword_score: float = 0.0
    metadata: RAGMetadata = Field(default_factory=RAGMetadata)


class WorldbookFilters(BaseModel):
    entity_ids: Optional[List[str]] = None
    character_ids: Optional[List[str]] = None
    location_ids: Optional[List[str]] = None
    faction_ids: Optional[List[str]] = None
    item_ids: Optional[List[str]] = None
    tags: Optional[List[str]] = None
    relation_types: Optional[List[str]] = None


class WorldbookHints(WorldbookFilters):
    pass


class RAGSearchRequest(BaseModel):
    query: str
    project_id: Optional[str] = None
    novel_id: Optional[str] = None
    top_k: int = 10
    page: Optional[int] = None
    page_size: Optional[int] = None
    min_score: float = 0.0
    keyword: Optional[str] = None
    worldbook_filters: Optional[WorldbookFilters] = None
    worldbook_hints: Optional[WorldbookHints] = None


class RAGSearchResponse(BaseModel):
    hits: List[RAGChunk] = Field(default_factory=list)
    debug: Dict[str, Any] = Field(default_factory=dict)


class RAGIngestRequest(BaseModel):
    text: str
    project_id: Optional[str] = None
    novel_id: Optional[str] = None
    source: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None


class RAGIngestResponse(BaseModel):
    inserted: int
    meta: Dict[str, Any] = Field(default_factory=dict)


class RagMatchedTerm(BaseModel):
    """關鍵詞匹配的簡易結構，提供高亮與權重參考。"""

    term: str
    weight: Optional[float] = None
    positions: Optional[List[int]] = None


class RagScoreBreakdown(BaseModel):
    """Hybrid score 的拆解資訊，便於除錯與觀測。"""

    alpha: Optional[float] = None
    beta: Optional[float] = None
    raw_vector_score: Optional[float] = None
    raw_keyword_score: Optional[float] = None
    vector_norm: Optional[float] = None
    keyword_norm: Optional[float] = None
    hybrid_score: Optional[float] = None
    matched_terms: Optional[List[RagMatchedTerm]] = None


class RagSearchHit(BaseModel):
    doc_id: str
    project_id: Optional[str] = None
    novel_id: Optional[str] = None
    chunk_id: Optional[str] = None
    chunk_index: Optional[int] = None
    content: str
    vector_score: Optional[float] = None
    keyword_score: Optional[float] = None
    hybrid_score: Optional[float] = None
    rank: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = None
    score_breakdown: Optional[RagScoreBreakdown] = None
    matched_terms: Optional[List[RagMatchedTerm]] = None
    explain: Optional[Dict[str, Any]] = None


class RagSearchDebug(BaseModel):
    backend: Optional[str] = None
    query: Optional[str] = None
    top_k: Optional[int] = None
    alpha: Optional[float] = None
    beta: Optional[float] = None
    hit_count: Optional[int] = None
    elapsed_ms: Optional[float] = None
    query_terms: Optional[List[str]] = None


class RagSearchDebugResponse(BaseModel):
    hits: List[RagSearchHit] = Field(default_factory=list)
    debug: Optional[RagSearchDebug] = None


class RAGHealthResponse(BaseModel):
    enabled: bool
    backend: str
    project_id: Optional[str] = None
    novel_id: Optional[str] = None
    vector_index_rows: Optional[int] = None
    path: Optional[str] = None


class RAGIndexProjectStat(BaseModel):
    project_id: Optional[str] = None
    rows: int


class RAGIndexSummaryResponse(BaseModel):
    total_rows: int
    size_bytes: int
    path: str
    by_project: List[RAGIndexProjectStat] = Field(default_factory=list)
    extra: Dict[str, Any] = Field(default_factory=dict)


class RAGIndexClearRequest(BaseModel):
    project_id: Optional[str] = None
    novel_id: Optional[str] = None


class RAGIndexClearResponse(BaseModel):
    cleared_rows: int
    project_id: Optional[str] = None
    novel_id: Optional[str] = None
