import { defineStore } from 'pinia'
import { ref } from 'vue'
import { fetchContextInspector, type ContextInspectorRequest, type ContextInspectorResponse } from '@/api/storyEngine'

export const useStoryContextInspectorStore = defineStore('story-context-inspector', () => {
  const data = ref<ContextInspectorResponse | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  const loadByChapter = async (request: ContextInspectorRequest) => {
    loading.value = true
    error.value = null
    try {
      data.value = await fetchContextInspector({
        use_rag: request.use_rag ?? true,
        rag_top_k: request.rag_top_k ?? 5,
        ...request,
      })
      return data.value
    } catch (err: any) {
      error.value = err?.response?.data?.detail || err?.message || 'Context inspector 請求失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  const loadByRawContext = async (request: ContextInspectorRequest) => {
    loading.value = true
    error.value = null
    try {
      data.value = await fetchContextInspector({
        use_rag: request.use_rag ?? false,
        rag_top_k: request.rag_top_k ?? 5,
        ...request,
      })
      return data.value
    } catch (err: any) {
      error.value = err?.response?.data?.detail || err?.message || 'Context inspector 請求失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  return {
    data,
    loading,
    error,
    loadByChapter,
    loadByRawContext,
  }
})
