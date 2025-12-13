import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import axios from 'axios'
import {
  type RAGSearchRequest,
  type RagSearchHit,
  type RagSearchDebugResponse,
  type RAGSearchDebug,
  searchRagDebug,
} from '@/api/rag'

const normalizeError = (err: unknown): string => {
  if (axios.isAxiosError(err)) {
    const data = err.response?.data
    if (typeof data === 'string') return data
    if (data && typeof data === 'object' && !Array.isArray(data) && typeof data.detail === 'string') {
      return data.detail
    }
  }
  if (err instanceof Error) return err.message
  return '搜尋失敗，請稍後再試'
}

export const useRagSearchDebugStore = defineStore('ragSearchDebug', () => {
  const request = ref<RAGSearchRequest>({
    query: '',
    project_id: 'default',
    novel_id: null,
    top_k: 8,
    min_score: 0,
  })
  const hits = ref<RagSearchHit[]>([])
  const selectedHit = ref<RagSearchHit | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)
  const debugInfo = ref<RAGSearchDebug | null>(null)
  const page = ref<number>(1)
  const pageSize = ref<number>(request.value.top_k ?? 8)
  const total = ref<number>(0)
  const hasMore = ref<boolean>(false)

  const runDebugSearch = async (override?: Partial<RAGSearchRequest>) => {
    const payload: RAGSearchRequest = { ...request.value, ...override }
    const query = (payload.query || '').trim()
    const queryChanged = override?.query !== undefined && override.query !== request.value.query
    const nextPageSize = override?.page_size ?? override?.top_k ?? pageSize.value ?? payload.top_k ?? 8
    const nextPage = override?.page ?? (queryChanged ? 1 : page.value)
    if (!query) {
      error.value = '請輸入查詢文字'
      hits.value = []
      selectedHit.value = null
      total.value = 0
      hasMore.value = false
      return []
    }
    loading.value = true
    error.value = null
    try {
      const res: RagSearchDebugResponse = await searchRagDebug({
        ...payload,
        query,
        top_k: Math.max(nextPageSize, 1),
        page: Math.max(1, nextPage || 1),
        page_size: Math.max(nextPageSize, 1),
      })
      hits.value = res.hits || []
      debugInfo.value = res.debug ?? null
      page.value = res.page ?? Math.max(1, nextPage || 1)
      pageSize.value = res.page_size ?? Math.max(nextPageSize, 1)
      total.value = res.total ?? hits.value.length
      hasMore.value = res.has_more ?? false
      request.value = {
        ...payload,
        query,
        page: page.value,
        page_size: pageSize.value,
        top_k: pageSize.value,
      }
      selectedHit.value = hits.value[0] ?? null
    } catch (err: unknown) {
      error.value = normalizeError(err)
      hits.value = []
      debugInfo.value = null
      selectedHit.value = null
      total.value = 0
      hasMore.value = false
    } finally {
      loading.value = false
    }
    return hits.value
  }

  const selectHit = (hit: RagSearchHit) => {
    selectedHit.value = hit
  }

  const setPartition = (projectId?: string | null, novelId?: string | null) => {
    request.value.project_id = projectId ?? null
    request.value.novel_id = novelId ?? null
  }

  const hasResult = computed(() => hits.value.length > 0)
  const scoreSummary = computed(() => {
    if (!hits.value.length) return null
    const scores = hits.value
      .map((h) => h.hybrid_score ?? h.vector_score ?? h.keyword_score)
      .filter((v): v is number => typeof v === 'number')
    if (!scores.length) return null
    const total = scores.reduce((acc, n) => acc + n, 0)
    return {
      max: Math.max(...scores),
      min: Math.min(...scores),
      avg: total / scores.length,
    }
  })

  const totalPages = computed(() => {
    const size = pageSize.value || 1
    return Math.max(1, Math.ceil(total.value / size))
  })

  const canLoadNext = computed(() => hasMore.value || page.value < totalPages.value)

  const goToPage = async (targetPage: number) => {
    const safePage = Number.isFinite(targetPage) && targetPage > 0 ? Math.floor(targetPage) : 1
    return runDebugSearch({ page: safePage, page_size: pageSize.value, top_k: pageSize.value })
  }

  const nextPage = async () => goToPage(page.value + 1)
  const prevPage = async () => goToPage(Math.max(1, page.value - 1))

  return {
    request,
    hits,
    selectedHit,
    loading,
    error,
    debugInfo,
    page,
    pageSize,
    total,
    hasMore,
    totalPages,
    canLoadNext,
    hasResult,
    scoreSummary,
    runDebugSearch,
    selectHit,
    setPartition,
    nextPage,
    prevPage,
    goToPage,
  }
})
