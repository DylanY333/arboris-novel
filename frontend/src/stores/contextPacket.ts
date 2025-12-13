import { defineStore } from 'pinia'
import type { ContextPacket } from '@/api/context'
import { ContextAPI } from '@/api/context'

export const useContextPacketStore = defineStore('context-packet', {
  state: () => ({
    packet: null as ContextPacket | null,
    loading: false,
    error: null as string | null
  }),
  actions: {
    async load(projectId: string, query: string, topKChunks = 5, topKSummaries = 5) {
      this.loading = true
      this.error = null
      try {
        this.packet = await ContextAPI.getPacket(projectId, query, topKChunks, topKSummaries)
        return this.packet
      } catch (err: any) {
        this.error = err?.message || '獲取上下文包失敗'
        throw err
      } finally {
        this.loading = false
      }
    }
  }
})
