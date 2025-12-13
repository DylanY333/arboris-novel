import { defineStore } from 'pinia'
import { ref } from 'vue'
import { highlightAPI, type HighlightNode } from '@/api/highlights'

export const useHighlightsStore = defineStore('highlights', () => {
  const highlightsByChapter = ref<Record<number, HighlightNode[]>>({})
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function extractForChapter(chapterId: number) {
    loading.value = true
    error.value = null
    try {
      const result = await highlightAPI.extractForChapter(chapterId)
      highlightsByChapter.value[chapterId] = result
      return result
    } catch (err) {
      error.value = err instanceof Error ? err.message : '抽取高光失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchByChapter(chapterId: number) {
    loading.value = true
    error.value = null
    try {
      const result = await highlightAPI.fetchByChapter(chapterId)
      highlightsByChapter.value[chapterId] = result
      return result
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取高光失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  return {
    highlightsByChapter,
    loading,
    error,
    extractForChapter,
    fetchByChapter,
  }
})
