import axios from 'axios'
import { defineStore } from 'pinia'
import { ref } from 'vue'
import { ingestRagDocuments, type RagIngestDocument, type RagIngestionReport } from '@/api/rag'

type IngestOptions = {
  projectId?: string | null
  documents?: RagIngestDocument[]
}

const createDefaultDocument = (): RagIngestDocument => ({
  id: '',
  content: '',
  content_type: 'text',
  metadata: {},
})

export const useRagIngestStore = defineStore('ragIngest', () => {
  const documents = ref<RagIngestDocument[]>([createDefaultDocument()])
  const lastReport = ref<RagIngestionReport | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)

  const setDocuments = (docs: RagIngestDocument[]) => {
    documents.value = docs.map((doc) => ({
      id: doc.id ?? '',
      content: doc.content ?? '',
      content_type: doc.content_type ?? 'text',
      metadata: doc.metadata ?? {},
    }))
  }

  const addDocument = () => {
    documents.value = [...documents.value, createDefaultDocument()]
  }

  const removeDocument = (index: number) => {
    documents.value = documents.value.filter((_, idx) => idx !== index)
  }

  const updateDocument = (index: number, patch: Partial<RagIngestDocument>) => {
    const next = documents.value.slice()
    const target = next[index]
    if (!target) return
    next[index] = {
      ...target,
      ...patch,
      content_type: patch.content_type ?? target.content_type ?? 'text',
      metadata: patch.metadata ?? target.metadata ?? {},
    }
    documents.value = next
  }

  const resetReport = () => {
    lastReport.value = null
    error.value = null
  }

  const isRecord = (val: unknown): val is Record<string, unknown> =>
    typeof val === 'object' && val !== null && !Array.isArray(val)

  const normalizeError = (err: unknown): string => {
    if (axios.isAxiosError(err)) {
      const detail = err.response?.data
      if (typeof detail === 'string') {
        return detail
      }
      if (isRecord(detail) && typeof detail.detail === 'string') {
        return detail.detail
      }
      return err.message
    }
    if (err instanceof Error) {
      return err.message
    }
    return 'ingest 失敗，請稍後再試'
  }

  const ingest = async (options?: IngestOptions) => {
    const payloadDocs = (options?.documents ?? documents.value).map((doc) => ({
      id: doc.id ?? undefined,
      content: doc.content ?? '',
      content_type: doc.content_type ?? 'text',
      metadata: doc.metadata ?? {},
    }))

    if (!payloadDocs.length) {
      error.value = '請至少提供一個文件'
      return null
    }

    documents.value = payloadDocs
    loading.value = true
    error.value = null
    try {
      const report = await ingestRagDocuments({
        documents: payloadDocs,
        project_id: options?.projectId ?? undefined,
      })
      lastReport.value = report
      return report
    } catch (err: unknown) {
      error.value = normalizeError(err)
      return null
    } finally {
      loading.value = false
    }
  }

  return {
    documents,
    lastReport,
    loading,
    error,
    setDocuments,
    addDocument,
    removeDocument,
    updateDocument,
    resetReport,
    ingest,
  }
})
