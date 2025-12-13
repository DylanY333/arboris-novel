import { defineStore } from 'pinia'
import type {
  TokenEstimate,
  TokenEstimateRequestPayload,
  TokenUsagePayload,
  TokenUsageRecord,
  TokenUsageSummary,
  UsageQuery,
} from '@/api/token'
import { TokenAPI } from '@/api/token'

interface UsageState {
  filters: UsageQuery
  items: TokenUsageRecord[]
  total: number
}

export const useTokenMeterStore = defineStore('token-meter', {
  state: () => ({
    estimate: null as TokenEstimate | null,
    summary: null as TokenUsageSummary | null,
    usage: {
      filters: {},
      items: [] as TokenUsageRecord[],
      total: 0,
    } as UsageState,
    loadingEstimate: false,
    loadingUsage: false,
    loadingSummary: false,
    error: null as string | null,
  }),
  actions: {
    async estimateTokens(payload: TokenEstimateRequestPayload) {
      this.loadingEstimate = true
      this.error = null
      try {
        const result = await TokenAPI.estimate(payload)
        this.estimate = result
        return result
      } catch (error: any) {
        this.error = error?.message || '估算 Token 成本失败'
        throw error
      } finally {
        this.loadingEstimate = false
      }
    },
    async recordUsage(payload: TokenUsagePayload) {
      try {
        const record = await TokenAPI.recordUsage(payload)
        if (this.usage.items.length > 0) {
          this.usage.items.unshift(record)
          this.usage.items = this.usage.items.slice(0, 200)
        }
        return record
      } catch (error: any) {
        this.error = error?.message || '记录 Token 使用失败'
        throw error
      }
    },
    async loadUsage(query: UsageQuery) {
      this.loadingUsage = true
      this.error = null
      try {
        const data = await TokenAPI.listUsage(query)
        this.usage = {
          items: data.items,
          total: data.total,
          filters: { ...query },
        }
      } catch (error: any) {
        this.error = error?.message || '获取 Token 使用记录失败'
        throw error
      } finally {
        this.loadingUsage = false
      }
    },
    async loadSummary(projectId?: string) {
      this.loadingSummary = true
      this.error = null
      try {
        this.summary = await TokenAPI.summary(projectId)
      } catch (error: any) {
        this.error = error?.message || '获取 Token 概览失败'
        throw error
      } finally {
        this.loadingSummary = false
      }
    },
    async exportUsage(projectId: string, limit = 1000, format: 'csv' | 'json' = 'csv', since?: string, stage?: string, flow?: string) {
      return await TokenAPI.exportUsage(projectId, limit, format, since, stage, flow)
    },
  },
})
