import { defineStore } from 'pinia'
import type { OrchestratorRunPayload, OrchestratorRunResult } from '@/api/orchestrator'
import { OrchestratorAPI } from '@/api/orchestrator'

export const useOrchestratorStore = defineStore('orchestrator', {
  state: () => ({
    lastResult: null as OrchestratorRunResult | null,
    loading: false,
    error: null as string | null
  }),
  actions: {
    async run(payload: OrchestratorRunPayload) {
      this.loading = true
      this.error = null
      try {
        const result = await OrchestratorAPI.run(payload)
        this.lastResult = result
        return result
      } catch (err: any) {
        this.error = err?.message || '協調器執行失敗'
        throw err
      } finally {
        this.loading = false
      }
    }
  }
})
