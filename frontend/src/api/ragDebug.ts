import axios from 'axios'

export type RagTraceExplain = {
  vector_reason?: string | null
  keyword_reason?: string | null
  hybrid_formula?: string | null
  why_ranked_here?: string | null
}

export type RagTraceResult = {
  doc_id: string
  chunk_id?: string | null
  content: string
  vector_score?: number | null
  keyword_score?: number | null
  hybrid_score?: number | null
  rank: number
  metadata: Record<string, unknown>
  explain?: RagTraceExplain | null
}

export type RagTraceDebug = {
  backend?: string | null
  query?: string | null
  top_n?: number | null
  hit_count?: number | null
  project_id?: string | null
  novel_id?: string | null
  elapsed_ms?: number | null
  query_terms?: string[] | null
  alpha?: number | null
  beta?: number | null
  [key: string]: unknown
}

export type RagTraceRequest = {
  query: string
  top_n?: number
  project_id?: string | null
  projectId?: string | null
  novel_id?: string | null
  novelId?: string | null
}

export type RagTraceResponse = {
  results: RagTraceResult[]
  debug: RagTraceDebug
}

export const searchRagTrace = async (payload: RagTraceRequest): Promise<RagTraceResponse> => {
  const body: RagTraceRequest = {
    query: payload.query,
    top_n: payload.top_n ?? 8,
    project_id: payload.projectId ?? payload.project_id ?? null,
    novel_id: payload.novelId ?? payload.novel_id ?? null,
  }
  const res = await axios.post('/api/rag/debug/search_trace', body)
  return res.data as RagTraceResponse
}

