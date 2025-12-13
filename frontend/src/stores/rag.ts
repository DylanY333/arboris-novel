/** @deprecated 請改用 api/rag.ts + useRagDebugStore 或視圖內本地 state。保留僅供過渡使用。 */
import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { searchRAG, type RAGHitUnified, type RAGSearchRequest, type RAGSearchResponseUnified } from '@/api/rag'

export type RagHit = RAGHitUnified

export const useRagStore = defineStore('rag', () => {
  const hits = ref<RagHit[]>([])
  const results = hits
  const loading = ref(false)
  const error = ref<string | null>(null)
  const query = ref('')
  const topK = ref(5)
  const selectedHit = ref<RagHit | null>(null)
  const page = ref(1)
  const pageSize = ref(5)
  const total = ref(0)
  const hasMore = ref(false)

  async function search(payload?: Partial<RAGSearchRequest>) {
    loading.value = true
    error.value = null
    try {
      const effectiveQuery = payload?.query ?? query.value
      const queryChanged = payload?.query !== undefined && payload.query !== query.value
      const effectiveTopK = payload?.top_k ?? payload?.page_size ?? topK.value
      const effectivePage = payload?.page ?? (queryChanged ? 1 : page.value ?? 1)
      const res: RAGSearchResponseUnified = await searchRAG({
        query: effectiveQuery,
        top_k: effectiveTopK,
        page: effectivePage,
        page_size: effectiveTopK,
        project_id: payload?.project_id ?? payload?.projectId,
        novel_id: payload?.novel_id ?? payload?.novelId,
        min_score: payload?.min_score,
        keyword: payload?.keyword ?? effectiveQuery,
      })
      hits.value = res.hits ?? []
      selectedHit.value = hits.value[0] ?? null
      page.value = res.page ?? effectivePage
      pageSize.value = res.page_size ?? effectiveTopK
      topK.value = res.page_size ?? effectiveTopK
      total.value = res.total ?? hits.value.length
      hasMore.value = res.has_more ?? false
      query.value = effectiveQuery
    } catch (err: unknown) {
      error.value = err instanceof Error ? err.message : '搜尋失敗'
      hits.value = []
      selectedHit.value = null
      total.value = 0
      hasMore.value = false
    } finally {
      loading.value = false
    }
    return hits.value
  }

  const totalPages = computed(() => {
    const size = pageSize.value || 1
    return Math.max(1, Math.ceil(total.value / size))
  })

  const canLoadNext = computed(() => hasMore.value || page.value < totalPages.value)

  const goToPage = async (targetPage: number) => {
    const safePage = Number.isFinite(targetPage) && targetPage > 0 ? Math.floor(targetPage) : 1
    return search({ page: safePage, page_size: pageSize.value, top_k: pageSize.value })
  }

  const nextPage = async () => goToPage(page.value + 1)
  const prevPage = async () => goToPage(Math.max(1, page.value - 1))

  return {
    results,
    hits,
    selectedHit,
    loading,
    error,
    query,
    topK,
    page,
    pageSize,
    total,
    hasMore,
    totalPages,
    canLoadNext,
    search,
    nextPage,
    prevPage,
    goToPage,
  }
})
