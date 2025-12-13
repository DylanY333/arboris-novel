import { defineStore } from 'pinia'
import { ref } from 'vue'
import { rewriteAPI, type RewriteRequest, type RewriteSuggestion } from '@/api/rewrite'

export const useRewriteStore = defineStore('rewrite', () => {
  const suggestions = ref<RewriteSuggestion[]>([])
  const historyId = ref<number | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchSuggestions(payload: RewriteRequest) {
    loading.value = true
    error.value = null
    try {
      const res = await rewriteAPI.fetchSuggestions(payload)
      suggestions.value = res.suggestions
      historyId.value = res.history_id
      return res
    } catch (err) {
      error.value = err instanceof Error ? err.message : '取得改寫建議失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function applySuggestion(suggestionId: string) {
    if (!historyId.value) {
      throw new Error('尚未取得改寫記錄')
    }
    loading.value = true
    error.value = null
    try {
      await rewriteAPI.applySuggestion({ history_id: historyId.value, suggestion_id: suggestionId })
    } catch (err) {
      error.value = err instanceof Error ? err.message : '套用失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  return {
    suggestions,
    historyId,
    loading,
    error,
    fetchSuggestions,
    applySuggestion,
  }
})
