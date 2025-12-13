import axios from 'axios'

export type RAGMetadata = {
  category?: string | null
  tags?: string[]
  source_path?: string | null
  extra?: Record<string, unknown>
}

export interface RagMatchedTerm {
  term: string
  weight?: number | null
  positions?: number[] | null
}

export interface RagScoreBreakdown {
  alpha?: number | null
  beta?: number | null
  raw_vector_score?: number | null
  raw_keyword_score?: number | null
  vector_norm?: number | null
  keyword_norm?: number | null
  hybrid_score?: number | null
  matched_terms?: RagMatchedTerm[] | null
}

export interface RAGScoreUnified {
  vector_score?: number | null
  keyword_score?: number | null
  hybrid_score?: number | null
  breakdown?: RagScoreBreakdown | null
}

export interface RAGHitUnified {
  doc_id: string
  /** Legacy aliases retained for backward compatibility; prefer doc_id/content/scores. TODO: remove after clients migrate. */
  id?: string | null
  document_id?: string | null
  chunk_id?: string | number | null
  chunk_index?: number | null
  content: string
  text?: string | null
  project_id?: string | null
  novel_id?: string | null
  metadata?: (RAGMetadata & Record<string, unknown>) | null
  scores: RAGScoreUnified
  score?: number | null
  vector_score?: number | null
  keyword_score?: number | null
  hybrid_score?: number | null
  score_breakdown?: RagScoreBreakdown | null
  matched_terms?: RagMatchedTerm[] | null
  rank?: number | null
  explain?: Record<string, unknown> | null
}

export type RAGChunk = RAGHitUnified
export type RagSearchHit = RAGHitUnified

export type RAGSearchRequest = {
  query: string
  projectId?: string | null
  novelId?: string | null
  project_id?: string | null
  novel_id?: string | null
  top_k?: number
  page?: number
  page_size?: number
  min_score?: number
  keyword?: string | null
}

export interface RAGSearchResponseUnified {
  hits: RAGHitUnified[]
  page: number
  page_size: number
  total: number
  has_more: boolean
  query?: string | null
  debug?: RAGSearchDebug | Record<string, unknown> | null
}

export type RAGSearchResponse = RAGSearchResponseUnified

export type RagContentType = 'text' | 'markdown' | 'code'

export type RagIngestDocument = {
  id?: string | null
  project_id?: string | null
  projectId?: string | null
  novel_id?: string | null
  novelId?: string | null
  content: string
  content_type?: RagContentType
  metadata?: Record<string, unknown>
}

export type RagDocumentIngestionReport = {
  document_id?: string | null
  project_id?: string | null
  novel_id?: string | null
  num_chunks: number
  num_embedded: number
  num_from_cache: number
  num_skipped_duplicate: number
  errors: string[]
}

export type RagIngestionReport = {
  project_id?: string | null
  novel_id?: string | null
  total_documents: number
  total_chunks: number
  total_embedded: number
  total_from_cache: number
  total_skipped_duplicate: number
  documents: RagDocumentIngestionReport[]
  success?: boolean
  error?: string | null
}

export type RagIngestRequest = {
  documents: RagIngestDocument[]
  project_id?: string | null
  projectId?: string | null
  novel_id?: string | null
  novelId?: string | null
}

export type RAGHealthResponse = {
  enabled: boolean
  backend: string
  project_id?: string | null
  novel_id?: string | null
  vector_index_rows?: number | null
  path?: string | null
  [key: string]: unknown
}

export type RAGIndexProjectStat = {
  project_id: string | null
  rows: number
}

export type RAGIndexSummary = {
  total_rows: number
  size_bytes: number
  path: string
  by_project: RAGIndexProjectStat[]
  [key: string]: unknown
}

export type RAGSearchDebug = {
  backend?: string
  query?: string
  top_k?: number
  hit_count?: number
  query_terms?: string[]
  alpha?: number
  beta?: number
  [key: string]: unknown
}

export const searchRAG = async (req: RAGSearchRequest): Promise<RAGSearchResponseUnified> => {
  const page = req.page ?? 1
  const pageSize = req.page_size ?? req.top_k ?? 10
  const payload: RAGSearchRequest = {
    query: req.query,
    project_id: req.projectId ?? req.project_id ?? undefined,
    novel_id: req.novelId ?? req.novel_id ?? undefined,
    top_k: pageSize,
    page,
    page_size: pageSize,
    min_score: req.min_score ?? 0,
    keyword: req.keyword ?? req.query,
  }
  const res = await axios.post('/api/rag/search', payload)
  return res.data as RAGSearchResponseUnified
}

export type RagSearchDebugResponse = RAGSearchResponseUnified

export const searchRagDebug = async (req: RAGSearchRequest): Promise<RagSearchDebugResponse> => {
  const page = req.page ?? 1
  const pageSize = req.page_size ?? req.top_k ?? 10
  const payload: RAGSearchRequest = {
    query: req.query,
    project_id: req.projectId ?? req.project_id ?? undefined,
    novel_id: req.novelId ?? req.novel_id ?? undefined,
    top_k: pageSize,
    page,
    page_size: pageSize,
    min_score: req.min_score ?? 0,
    keyword: req.keyword ?? req.query,
  }
  const res = await axios.post('/api/rag/search/debug', payload)
  return res.data as RagSearchDebugResponse
}

export const fetchRagHealth = async (
  projectId?: string | null,
  novelId?: string | null,
): Promise<RAGHealthResponse> => {
  const res = await axios.get('/api/rag/health', {
    params: {
      project_id: projectId ?? undefined,
      novel_id: novelId ?? undefined,
    },
  })
  return res.data as RAGHealthResponse
}

export const ingestRagDocuments = async (payload: RagIngestRequest): Promise<RagIngestionReport> => {
  const res = await axios.post('/api/rag/ingest', payload.documents, {
    params: {
      project_id: payload.projectId ?? payload.project_id ?? undefined,
      novel_id: payload.novelId ?? payload.novel_id ?? undefined,
    },
  })
  return res.data as RagIngestionReport
}

export const getRagIndexSummary = async (projectId?: string | null) => {
  const res = await axios.get('/api/rag/index/summary', {
    params: {
      project_id: projectId ?? undefined,
    },
  })
  return res.data as RAGIndexSummary
}

export const clearRagIndex = async (projectId: string | null, novelId?: string | null) => {
  const res = await axios.post('/api/rag/index/clear', { project_id: projectId, novel_id: novelId ?? undefined })
  return res.data
}
