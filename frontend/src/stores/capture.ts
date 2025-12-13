import { defineStore } from 'pinia'
import { ref } from 'vue'
import { InspirationAPI, type InspirationCapturePayload, type InspirationCaptureResult } from '@/api/inspiration'

export const useCaptureStore = defineStore('capture', () => {
  const capturedList = ref<InspirationCaptureResult[]>([])
  const currentCapture = ref<InspirationCaptureResult | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function captureFromSource(payload: InspirationCapturePayload) {
    loading.value = true
    error.value = null
    try {
      const result = await InspirationAPI.capture(payload)
      currentCapture.value = result
      capturedList.value = [result, ...capturedList.value].slice(0, 20)
      return result
    } catch (err) {
      error.value = err instanceof Error ? err.message : '解析失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchCapture(inspirationId: number) {
    loading.value = true
    error.value = null
    try {
      const result = await InspirationAPI.fetchCapture(inspirationId)
      currentCapture.value = result
      return result
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取靈感失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  return {
    capturedList,
    currentCapture,
    loading,
    error,
    captureFromSource,
    fetchCapture,
  }
})
