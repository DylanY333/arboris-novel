import { defineStore } from 'pinia'
import { ref } from 'vue'
import { CouncilAPI, type CouncilAskPayload, type CouncilRunPayload, type CouncilEstimate, type CouncilLogItem } from '@/api/council'

export const useCouncilStore = defineStore('council', () => {
  const loading = ref(false)
  const error = ref<string | null>(null)
  const lastEstimate = ref<CouncilEstimate | null>(null)
  const lastRun = ref<CouncilLogItem | null>(null)
  const logs = ref<CouncilLogItem[]>([])

  async function preview(payload: CouncilAskPayload) {
    loading.value = true
    error.value = null
    try {
      const result = await CouncilAPI.preview(payload)
      lastEstimate.value = result
      return result
    } catch (err) {
      error.value = err instanceof Error ? err.message : '預估失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function run(payload: CouncilRunPayload) {
    loading.value = true
    error.value = null
    try {
      const result = await CouncilAPI.run(payload)
      lastRun.value = result
      logs.value.unshift(result)
      return result
    } catch (err) {
      error.value = err instanceof Error ? err.message : '審議啟動失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchLogs(projectId: string, chapterId?: number | null) {
    loading.value = true
    error.value = null
    try {
      const response = await CouncilAPI.listLogs(projectId, chapterId, 10, 0)
      logs.value = response.items
      return response.items
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取審議紀錄失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  return {
    loading,
    error,
    lastEstimate,
    lastRun,
    logs,
    preview,
    run,
    fetchLogs,
  }
})
