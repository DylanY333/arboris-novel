import { defineStore } from 'pinia'
import { ref } from 'vue'
import { habitsAPI, type MonthlyReport } from '@/api/habits'

export const useHabitsStore = defineStore('habits', () => {
  const currentReport = ref<MonthlyReport | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchMonthlyReport(month?: string) {
    loading.value = true
    error.value = null
    try {
      const report = await habitsAPI.fetchMonthlyReport(month)
      currentReport.value = report
      return report
    } catch (err) {
      error.value = err instanceof Error ? err.message : '取得月報失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  return {
    currentReport,
    loading,
    error,
    fetchMonthlyReport,
  }
})
