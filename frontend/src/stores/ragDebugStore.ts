import { defineStore } from 'pinia'
import { computed, reactive, ref } from 'vue'
import axios from 'axios'
import {
  type RAGChunk,
  type RAGHealthResponse,
  type RAGIndexSummary,
  type RAGSearchRequest,
  type RAGSearchResponse,
  searchRAG,
  getRagIndexSummary,
  clearRagIndex,
  fetchRagHealth,
} from '@/api/rag'
import {
  type RagTraceExplain,
  type RagTraceDebug,
  type RagTraceRequest,
  type RagTraceResponse,
  type RagTraceResult,
  searchRagTrace,
} from '@/api/ragDebug'

export type RagDebugHit = RAGChunk & {
  hybrid_score?: number | null
  chunk_index?: number | string | null
}

export type InspectorChunk = {
  id: string
  document_id: string
  chunk_index: number | string | null
  text: string
  metadata: Record<string, unknown>
  vector_score?: number
  keyword_score?: number
  hybrid_score?: number
}

export type InspectorDocument = {
  documentId: string
  metadata: Record<string, unknown>
  chunks: InspectorChunk[]
  timestamp?: string | null
}

type SearchParams = {
  query: string
  topK: number
  projectId: string | null
  novelId: string | null
  minScore: number
  page: number
}

type SearchOverride = Partial<SearchParams> & {
  page?: number
  pageSize?: number
  page_size?: number
}

const hitKey = (hit: RagDebugHit): string => {
  const doc = hit.document_id || hit.id || 'unknown'
  const chunk = hit.chunk_index ?? hit.chunk_id ?? ''
  return `${doc}:${chunk}`
}

export const useRagDebugStore = defineStore('ragDebug', () => {
  const state = reactive<SearchParams>({
    query: '',
    topK: 8,
    projectId: 'default',
    novelId: null,
    minScore: 0,
    page: 1,
  })
  const currentProjectId = ref<string>('default')
  const currentNovelId = ref<string | null>(null)

  const loading = ref(false)
  const error = ref<string | null>(null)
  const hits = ref<RagDebugHit[]>([])
  const selectedHit = ref<RagDebugHit | null>(null)
  const rawResponse = ref<unknown>(null)
  const debugInfo = ref<Record<string, unknown> | null>(null)
  const page = ref<number>(1)
  const pageSize = ref<number>(state.topK)
  const total = ref<number>(0)
  const hasMore = ref<boolean>(false)

  const health = ref<RAGHealthResponse | null>(null)
  const loadingHealth = ref(false)

  const indexSummary = ref<RAGIndexSummary | null>(null)
  const indexSummaryLoading = ref(false)
  const indexSummaryError = ref<string | null>(null)

  const indexDocuments = ref<InspectorDocument[]>([])
  const loadingIndex = ref(false)
  const indexError = ref<string | null>(null)
  const lastIndexLoadedAt = ref<string | null>(null)

  const isRecord = (val: unknown): val is Record<string, unknown> =>
    typeof val === 'object' && val !== null && !Array.isArray(val)

  const normalizeError = (err: unknown): string => {
    if (axios.isAxiosError(err)) {
      const data = err.response?.data
      if (typeof data === 'string') {
        return data
      }
      if (isRecord(data) && typeof data.detail === 'string') {
        return data.detail
      }
    }
    if (err instanceof Error) {
      return err.message
    }
    return '操作失敗'
  }

  const searchDebug = async (override?: SearchOverride) => {
    const params = { ...state, ...override }
    const q = (params.query || '').trim()
    const queryChanged = override?.query !== undefined && override.query !== state.query
    const nextPage = override?.page ?? override?.page_size ?? (queryChanged ? 1 : page.value)
    const nextPageSize = override?.pageSize ?? override?.page_size ?? override?.topK ?? params.topK
    if (!q) {
      error.value = '請輸入查詢文字'
      return []
    }
    loading.value = true
    error.value = null
    try {
      const payload: RAGSearchRequest = {
        query: q,
        project_id: params.projectId || currentProjectId.value || undefined,
        novel_id: params.novelId || currentNovelId.value || undefined,
        top_k: Math.max(nextPageSize || params.topK || 1, 1),
        page: Math.max(1, nextPage || 1),
        page_size: Math.max(nextPageSize || params.topK || 1, 1),
        min_score: params.minScore,
        keyword: q,
      }
      const res: RAGSearchResponse = await searchRAG(payload)
      hits.value = res.hits || []
      rawResponse.value = res
      debugInfo.value = res.debug || null
      page.value = res.page ?? Math.max(1, nextPage || 1)
      pageSize.value = res.page_size ?? Math.max(nextPageSize || params.topK || 1, 1)
      total.value = res.total ?? hits.value.length
      hasMore.value = res.has_more ?? false
      Object.assign(state, params, {
        query: q,
        topK: pageSize.value,
        page: page.value,
      })
      currentProjectId.value = state.projectId ?? currentProjectId.value
      currentNovelId.value = state.novelId ?? currentNovelId.value
      selectedHit.value = hits.value[0] ?? null
    } catch (err: unknown) {
      error.value = normalizeError(err)
      hits.value = []
      rawResponse.value = null
      debugInfo.value = null
      selectedHit.value = null
      total.value = 0
      hasMore.value = false
    } finally {
      loading.value = false
    }
    return hits.value
  }

  const selectHit = (hitId: string | number) => {
    const target = hits.value.find(
      (h) =>
        h.id === hitId ||
        h.document_id === hitId ||
        String(hitId) === hitKey(h) ||
        String(hitId) === String(h.chunk_id ?? h.chunk_index),
    )
    selectedHit.value = target || null
  }

  const fetchHealth = async () => {
    loadingHealth.value = true
    error.value = null
    try {
      health.value = await fetchRagHealth(currentProjectId.value || null, currentNovelId.value)
    } catch (err: unknown) {
      error.value = normalizeError(err)
      health.value = null
    } finally {
      loadingHealth.value = false
    }
    return health.value
  }

  const fetchIndexSummary = async () => {
    indexSummaryLoading.value = true
    indexSummaryError.value = null
    try {
      indexSummary.value = await getRagIndexSummary(currentProjectId.value || null)
    } catch (err: unknown) {
      indexSummaryError.value = normalizeError(err)
      indexSummary.value = null
    } finally {
      indexSummaryLoading.value = false
    }
    return indexSummary.value
  }

  const clearIndex = async (projectId: string | null, novelId?: string | null) => {
    indexSummaryError.value = null
    await clearRagIndex(projectId ?? currentProjectId.value ?? null, novelId ?? currentNovelId.value ?? null)
    await fetchIndexSummary()
  }

  const coerceMetadata = (val: unknown): Record<string, unknown> => (isRecord(val) ? val : {})

  const normalizeChunk = (raw: unknown, fallbackDocId: string, fallbackIndex: number): InspectorChunk | null => {
    if (!isRecord(raw)) return null
    const docIdRaw = raw.document_id ?? raw.documentId ?? raw.id ?? fallbackDocId
    const document_id =
      typeof docIdRaw === 'string'
        ? docIdRaw
        : typeof docIdRaw === 'number'
          ? String(docIdRaw)
          : fallbackDocId

    const chunkIndexRaw = raw.chunk_index ?? raw.chunkId ?? raw.chunk_id
    const chunk_index =
      typeof chunkIndexRaw === 'number' || typeof chunkIndexRaw === 'string' ? chunkIndexRaw : null

    const textVal = raw.text ?? raw.content
    const text = typeof textVal === 'string' ? textVal : ''
    if (!text) return null

    const idRaw = raw.id ?? raw.chunk_id ?? raw.chunkId ?? `${document_id}-${chunk_index ?? fallbackIndex}`
    const id = typeof idRaw === 'string' ? idRaw : String(idRaw ?? `${document_id}-${chunk_index ?? fallbackIndex}`)

    const vector_score = typeof raw.vector_score === 'number' ? raw.vector_score : undefined
    const keyword_score = typeof raw.keyword_score === 'number' ? raw.keyword_score : undefined
    const hybrid_score = typeof raw.hybrid_score === 'number' ? raw.hybrid_score : undefined

    return {
      id,
      document_id,
      chunk_index,
      text,
      metadata: coerceMetadata(raw.metadata ?? raw.meta ?? raw.metadata_json ?? raw.metadataJson ?? {}),
      vector_score,
      keyword_score,
      hybrid_score,
    }
  }

  const normalizeDocument = (raw: unknown, idx: number): InspectorDocument | null => {
    if (!isRecord(raw)) return null
    const docIdRaw = raw.documentId ?? raw.document_id ?? raw.id ?? `doc-${idx}`
    const documentId =
      typeof docIdRaw === 'string' ? docIdRaw : typeof docIdRaw === 'number' ? String(docIdRaw) : `doc-${idx}`
    const metadata = coerceMetadata(raw.metadata)
    const timestamp =
      typeof raw.timestamp === 'string'
        ? raw.timestamp
        : typeof raw.created_at === 'string'
          ? raw.created_at
          : typeof raw.updated_at === 'string'
            ? raw.updated_at
            : null
    const chunksRaw = Array.isArray(raw.chunks) ? raw.chunks : []
    const normalizedChunks = chunksRaw
      .map((chunk, chunkIdx) => normalizeChunk(chunk, documentId, chunkIdx))
      .filter((c): c is InspectorChunk => Boolean(c))

    return {
      documentId,
      metadata,
      timestamp,
      chunks: normalizedChunks,
    }
  }

  const normalizeIndexPayload = (payload: unknown): InspectorDocument[] => {
    const docs = new Map<string, InspectorDocument>()

    const ensureDoc = (docId: string, metadata: Record<string, unknown>, timestamp: string | null) => {
      if (!docs.has(docId)) {
        docs.set(docId, { documentId: docId, metadata, timestamp, chunks: [] })
      } else if (docs.get(docId)) {
        const existing = docs.get(docId)!
        if (!Object.keys(existing.metadata).length && Object.keys(metadata).length) {
          existing.metadata = metadata
        }
        if (!existing.timestamp && timestamp) {
          existing.timestamp = timestamp
        }
      }
    }

    const pushChunk = (
      docId: string,
      chunk: InspectorChunk,
      metadata: Record<string, unknown>,
      timestamp: string | null,
    ) => {
      ensureDoc(docId, metadata, timestamp)
      docs.get(docId)!.chunks.push(chunk)
    }

    if (Array.isArray(payload)) {
      payload.forEach((item, idx) => {
        const chunk = normalizeChunk(item, `doc-${idx}`, idx)
        if (!chunk) return
        const meta = isRecord(item) ? coerceMetadata(item.metadata ?? {}) : {}
        const timestamp =
          isRecord(item) && typeof item.created_at === 'string'
            ? item.created_at
            : isRecord(item) && typeof item.timestamp === 'string'
              ? item.timestamp
              : null
        pushChunk(chunk.document_id, chunk, meta, timestamp)
      })
    } else if (isRecord(payload) && Array.isArray(payload.documents)) {
      payload.documents.forEach((docRaw, docIdx) => {
        const doc = normalizeDocument(docRaw, docIdx)
        if (!doc) return
        ensureDoc(doc.documentId, doc.metadata, doc.timestamp ?? null)
        doc.chunks.forEach((chunk) => pushChunk(doc.documentId, chunk, doc.metadata, doc.timestamp ?? null))
      })
    } else if (isRecord(payload) && Array.isArray(payload.data)) {
      payload.data.forEach((item, idx) => {
        const chunk = normalizeChunk(item, `doc-${idx}`, idx)
        if (!chunk) return
        const meta = isRecord(item) ? coerceMetadata(item.metadata ?? {}) : {}
        const timestamp =
          isRecord(item) && typeof item.created_at === 'string'
            ? item.created_at
            : isRecord(item) && typeof item.timestamp === 'string'
              ? item.timestamp
              : null
        pushChunk(chunk.document_id, chunk, meta, timestamp)
      })
    }

    return Array.from(docs.values())
  }

  const fetchIndexDocuments = async (): Promise<InspectorDocument[]> => {
    loadingIndex.value = true
    indexError.value = null
    try {
      const res = await axios.get<unknown>('/api/rag/index/documents', {
        params: {
          project_id: currentProjectId.value || undefined,
          novel_id: currentNovelId.value || undefined,
        },
      })
      indexDocuments.value = normalizeIndexPayload(res.data)
      lastIndexLoadedAt.value = new Date().toISOString()
    } catch (err: unknown) {
      indexError.value = normalizeError(err)
      indexDocuments.value = []
    } finally {
      loadingIndex.value = false
    }
    return indexDocuments.value
  }

  const setQuery = (v: string) => (state.query = v)
  const setTopK = (v: number) => (state.topK = v)
  const setProjectId = (v: string | null) => {
    state.projectId = v
    currentProjectId.value = v ?? 'default'
  }
  const setNovelId = (v: string | null) => {
    state.novelId = v
    currentNovelId.value = v
  }
  const setMinScore = (v: number) => (state.minScore = v)

  const totalPages = computed(() => {
    const size = pageSize.value || 1
    return Math.max(1, Math.ceil(total.value / size))
  })

  const canLoadNext = computed(() => hasMore.value || page.value < totalPages.value)

  const goToPage = async (targetPage: number) => {
    const safePage = Number.isFinite(targetPage) && targetPage > 0 ? Math.floor(targetPage) : 1
    return searchDebug({ page: safePage, pageSize: pageSize.value, topK: pageSize.value })
  }

  const nextPage = async () => goToPage(page.value + 1)
  const prevPage = async () => goToPage(Math.max(1, page.value - 1))

  const changePartition = async (projectId?: string | null, novelId?: string | null) => {
    setProjectId(projectId ?? null)
    setNovelId(novelId ?? null)
    await Promise.all([fetchHealth(), fetchIndexSummary()])
    if (lastIndexLoadedAt.value) {
      await fetchIndexDocuments()
    }
  }

  return {
    // state
    query: computed({
      get: () => state.query,
      set: setQuery,
    }),
    topK: computed({
      get: () => state.topK,
      set: setTopK,
    }),
    projectId: computed({
      get: () => state.projectId,
      set: setProjectId,
    }),
    novelId: computed({
      get: () => state.novelId,
      set: setNovelId,
    }),
    currentProjectId: computed({
      get: () => currentProjectId.value,
      set: (v: string) => setProjectId(v || null),
    }),
    currentNovelId: computed({
      get: () => currentNovelId.value,
      set: (v: string | null) => setNovelId(v || null),
    }),
    minScore: computed({
      get: () => state.minScore,
      set: setMinScore,
    }),
    loading,
    error,
    hits,
    selectedHit,
    rawResponse,
    debugInfo,
    page,
    pageSize,
    total,
    hasMore,
    totalPages,
    canLoadNext,

    // health/index
    health,
    loadingHealth,
    indexSummary,
    indexSummaryLoading,
    indexSummaryError,
    indexDocuments,
    loadingIndex,
    indexError,
    lastIndexLoadedAt,

    // actions
    searchDebug,
    selectHit,
    fetchHealth,
    fetchIndexSummary,
    clearIndex,
    fetchIndexDocuments,
    changePartition,
    nextPage,
    prevPage,
    goToPage,
  }
})

type RagTraceState = {
  query: string
  projectId: string
  novelId: string | null
  topN: number
}

export const useRagDebugTraceStore = defineStore('ragDebugTraceV3', () => {
  const state = reactive<RagTraceState>({
    query: '',
    projectId: 'default',
    novelId: null,
    topN: 6,
  })

  const loading = ref(false)
  const error = ref<string | null>(null)
  const results = ref<RagTraceResult[]>([])
  const selectedRank = ref<number | null>(null)
  const debugInfo = ref<RagTraceDebug | null>(null)
  const rawResponse = ref<RagTraceResponse | null>(null)

  const isRecord = (val: unknown): val is Record<string, unknown> =>
    typeof val === 'object' && val !== null && !Array.isArray(val)

  const normalizeMetadata = (meta: unknown): Record<string, unknown> => (isRecord(meta) ? meta : {})

  const normalizeResult = (item: RagTraceResult): RagTraceResult => ({
    ...item,
    metadata: normalizeMetadata(item.metadata),
  })

  const normalizeError = (err: unknown): string => {
    if (axios.isAxiosError(err)) {
      const data = err.response?.data
      if (typeof data === 'string') return data
      if (isRecord(data) && typeof data.detail === 'string') return data.detail
    }
    if (err instanceof Error) return err.message
    return '操作失敗'
  }

  const selectedResult = computed<RagTraceResult | null>(() => {
    if (selectedRank.value === null && results.value.length) {
      return results.value[0]
    }
    return results.value.find(r => r.rank === selectedRank.value) ?? null
  })

  const selectedExplain = computed<RagTraceExplain | null>(() => selectedResult.value?.explain ?? null)

  const scoreBars = computed(() => {
    const vector = selectedResult.value?.vector_score ?? 0
    const keyword = selectedResult.value?.keyword_score ?? 0
    const hybrid = selectedResult.value?.hybrid_score ?? vector
    const maxScore = Math.max(hybrid, vector, keyword, 0.0001)
    const toPercent = (value: number) => Math.min(100, Math.max(0, (value / maxScore) * 100))
    return {
      hybrid: toPercent(hybrid),
      vector: toPercent(vector),
      keyword: toPercent(keyword),
    }
  })

  const traceJson = computed(() => {
    const payload = {
      selected: selectedResult.value,
      debug: debugInfo.value,
    }
    return JSON.stringify(payload, null, 2)
  })

  const runTraceSearch = async (override?: Partial<RagTraceState>) => {
    const params = { ...state, ...override }
    const q = (params.query || '').trim()
    if (!q) {
      error.value = '請輸入查詢文字'
      return []
    }
    loading.value = true
    error.value = null
    try {
      const payload: RagTraceRequest = {
        query: q,
        top_n: Math.max(1, params.topN || 1),
        project_id: params.projectId || undefined,
        novel_id: params.novelId || undefined,
      }
      const res = await searchRagTrace(payload)
      results.value = (res.results || []).map(normalizeResult)
      debugInfo.value = res.debug || null
      rawResponse.value = res
      selectedRank.value = results.value[0]?.rank ?? null
      Object.assign(state, params, { query: q })
    } catch (err: unknown) {
      error.value = normalizeError(err)
      results.value = []
      debugInfo.value = null
      rawResponse.value = null
      selectedRank.value = null
    } finally {
      loading.value = false
    }
    return results.value
  }

  const selectRank = (rank: number | null) => {
    selectedRank.value = rank
  }

  return {
    query: computed({
      get: () => state.query,
      set: v => (state.query = v),
    }),
    projectId: computed({
      get: () => state.projectId,
      set: v => (state.projectId = v || 'default'),
    }),
    novelId: computed({
      get: () => state.novelId,
      set: v => (state.novelId = v),
    }),
    topN: computed({
      get: () => state.topN,
      set: v => (state.topN = Math.max(1, v || 1)),
    }),
    loading,
    error,
    results,
    selectedResult,
    selectedExplain,
    scoreBars,
    debugInfo,
    rawResponse,
    traceJson,
    runTraceSearch,
    selectRank,
  }
})
