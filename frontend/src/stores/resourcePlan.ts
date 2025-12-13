import { defineStore } from 'pinia'
import type { GeneratePlanPayload, ResourcePlanResponse } from '@/api/resourcePlan'
import { ResourcePlanAPI } from '@/api/resourcePlan'

export const useResourcePlanStore = defineStore('resource-plan', {
  state: () => ({
    currentPlan: null as ResourcePlanResponse | null,
    loading: false,
    error: null as string | null,
    lastProjectId: '' as string,
    lastChapterId: null as number | null,
  }),
  actions: {
    async fetchPlan(projectId: string, chapterId?: number | null) {
      this.loading = true
      this.error = null
      try {
        const plan = await ResourcePlanAPI.getPlan(projectId, chapterId)
        this.currentPlan = plan
        this.lastProjectId = projectId
        this.lastChapterId = chapterId ?? null
      } catch (error: any) {
        this.error = error?.message || '加载资源计划失败'
        throw error
      } finally {
        this.loading = false
      }
    },
    async generatePlan(payload: GeneratePlanPayload) {
      this.loading = true
      this.error = null
      try {
        const plan = await ResourcePlanAPI.generatePlan(payload)
        this.currentPlan = plan
        this.lastProjectId = payload.project_id
        this.lastChapterId = payload.chapter_id ?? null
        return plan
      } catch (error: any) {
        this.error = error?.message || '生成资源计划失败'
        throw error
      } finally {
        this.loading = false
      }
    },
    clearPlan() {
      this.currentPlan = null
      this.error = null
    },
  },
})
