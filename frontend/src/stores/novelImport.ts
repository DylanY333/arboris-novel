import { defineStore } from 'pinia'
import { ref } from 'vue'
import { importAPI, type ExtractionOptions, type ExtractionPlanPreview, type NovelImportRecord } from '@/api/import'

export const useNovelImportStore = defineStore('novelImport', () => {
  const records = ref<NovelImportRecord[]>([])
  const latestRecord = ref<NovelImportRecord | null>(null)
  const isUploading = ref(false)
  const error = ref<string | null>(null)
  const planPreviews = ref<Record<number, ExtractionPlanPreview>>({})
  const planLoading = ref<Record<number, boolean>>({})
  const planErrors = ref<Record<number, string | null>>({})
  const canceling = ref<Record<number, boolean>>({})

  async function fetchHistory() {
    error.value = null
    try {
      records.value = await importAPI.getImportHistory()
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取導入記錄失敗'
    }
  }

  async function upload(params: {
    file: File
    autoExtract?: boolean
    projectId?: string
    options?: ExtractionOptions
  }) {
    isUploading.value = true
    error.value = null
    try {
      const result = await importAPI.uploadNovelFile(params)
      latestRecord.value = result
      await fetchHistory()
      if (result.extraction_status === 'failed' && (params.autoExtract ?? false)) {
        const message =
          (result.extraction_result && (result.extraction_result as any).error) ||
          '自動拆解失敗，請稍後重試或檢查 AI 設定'
        error.value = message
      }
      return result
    } catch (err) {
      error.value = err instanceof Error ? err.message : '上傳失敗'
      throw err
    } finally {
      isUploading.value = false
    }
  }

  async function triggerExtraction(importId: number, options: ExtractionOptions) {
    const result = await importAPI.triggerExtraction(importId, options)
    latestRecord.value = result
    await fetchHistory()
    return result
  }

  async function refreshRecord(importId: number) {
    const result = await importAPI.getExtractionResult(importId)
    latestRecord.value = result
    await fetchHistory()
    return result
  }

  async function previewPlan(importId: number, options: ExtractionOptions) {
    planErrors.value[importId] = null
    planLoading.value[importId] = true
    try {
      const preview = await importAPI.previewPlan(importId, options)
      planPreviews.value[importId] = preview
      return preview
    } catch (err) {
      const message = err instanceof Error ? err.message : '取得拆解計畫失敗'
      planErrors.value[importId] = message
      throw err
    } finally {
      planLoading.value[importId] = false
    }
  }

  async function cancelImport(importId: number) {
    canceling.value[importId] = true
    try {
      const result = await importAPI.cancelImport(importId)
      latestRecord.value = result
      await fetchHistory()
      return result
    } finally {
      canceling.value[importId] = false
    }
  }

  async function clearPartial(importId: number) {
    const result = await importAPI.clearPartial(importId)
    latestRecord.value = result
    await fetchHistory()
    return result
  }

  return {
    records,
    latestRecord,
    isUploading,
    error,
    planPreviews,
    planLoading,
    planErrors,
    canceling,
    fetchHistory,
    upload,
    triggerExtraction,
    refreshRecord,
    previewPlan,
    cancelImport,
    clearPartial,
  }
})
