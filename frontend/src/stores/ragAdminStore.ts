import { defineStore } from 'pinia'
import { ref } from 'vue'
import { getRagIndexSummary } from '@/api/rag'

export type RagCorpusEntry = {
  id?: number | string
  source_path?: string
  chunks_count?: number | null
}

export const useRagAdminStore = defineStore('rag-admin', () => {
  const corpus = ref<RagCorpusEntry[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  const loadCorpus = async () => {
    loading.value = true
    error.value = null
    try {
      const res = await getRagIndexSummary()
      const data = Array.isArray(res) ? res : []
      corpus.value = data.map((item: any) => ({
        id: item?.id,
        source_path: item?.source_path,
        chunks_count: item?.chunks_count ?? null,
      }))
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取 corpus 失敗'
    } finally {
      loading.value = false
    }
    return corpus.value
  }

  return { corpus, loading, error, loadCorpus }
})
