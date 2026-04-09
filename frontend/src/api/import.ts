import { API_BASE_URL, API_PREFIX } from './novel'

const IMPORT_BASE = `${API_BASE_URL}${API_PREFIX}/import`

export interface ExtractionOptions {
  extract_characters: boolean
  extract_world_settings: boolean
  extract_relationships: boolean
  extract_timeline?: boolean
  extract_plot_points?: boolean
  custom_dimensions?: string[] | null
}

export interface NovelImportRecord {
  id: number
  user_id: number
  project_id?: string | null
  filename: string
  file_size: number
  file_format: string
  extraction_status: string
  extraction_result?: ExtractionResultPayload | null
  dimension_status?: Record<string, DimensionStatusEntry> | null
  progress_percent: number
  current_chunk: number
  total_chunks: number
  new_chunk_count?: number
  cached_chunk_count?: number
  created_at: string
}

export interface DimensionStatusEntry {
  status: string
  updated_at?: string
  error?: string
}

export interface ExtractionResultPayload {
  characters?: Array<Record<string, any>>
  world_settings?: Array<Record<string, any>>
  relationships?: any
  timeline?: any
  plot_points?: any
  custom?: Record<string, any>
  novel_decomp?: NovelDecompRuntimePayload
  mapping?: {
    project_id: string
    import_id: number
    relations_written: number
    plot_nodes_written: number
    plot_edges_written: number
    storylines_written: number
  }
}

export interface NovelDecompIngestReport {
  total_documents: number
  total_chunks: number
  total_embedded?: number
  success?: boolean
  [key: string]: unknown
}

export interface NovelDecompRuntimePayload {
  status: string
  invariant_id: string
  canonical_ingest_path: string
  documents_prepared: number
  ingest_report: NovelDecompIngestReport
  [key: string]: unknown
}

export const isNovelDecompRuntimePayload = (value: unknown): value is NovelDecompRuntimePayload => {
  if (!value || typeof value !== 'object') {
    return false
  }
  const payload = value as Record<string, unknown>
  const ingestReport = payload.ingest_report
  return (
    typeof payload.status === 'string' &&
    typeof payload.invariant_id === 'string' &&
    typeof payload.canonical_ingest_path === 'string' &&
    typeof payload.documents_prepared === 'number' &&
    !!ingestReport &&
    typeof ingestReport === 'object' &&
    typeof (ingestReport as Record<string, unknown>).total_documents === 'number' &&
    typeof (ingestReport as Record<string, unknown>).total_chunks === 'number'
  )
}

export interface ExtractionPlanTask {
  dimension: string
  prompt_name: string
  total_chunks: number
  cached_chunks: number
  new_chunks: number
  needs_llm: boolean
}

export interface ExtractionPlanPreview {
  import_id: number
  chunk_count: number
  expected_requests: number
  cached_requests: number
  new_requests: number
  tasks: ExtractionPlanTask[]
}

const withAuthHeader = async () => {
  const { useAuthStore } = await import('@/stores/auth')
  const authStore = useAuthStore()
  const headers = new Headers()
  if (authStore.token) {
    headers.set('Authorization', `Bearer ${authStore.token}`)
  }
  return headers
}

export const importAPI = {
  async uploadNovelFile(params: {
    file: File
    autoExtract?: boolean
    projectId?: string
    options?: ExtractionOptions
  }): Promise<NovelImportRecord> {
    const headers = await withAuthHeader()
    const formData = new FormData()
    formData.append('file', params.file)
    formData.append('auto_extract', String(params.autoExtract ?? false))
    if (params.projectId) {
      formData.append('project_id', params.projectId)
    }
    if (params.options) {
      formData.append('extraction_options', JSON.stringify(params.options))
    }
    const response = await fetch(`${IMPORT_BASE}/upload`, {
      method: 'POST',
      body: formData,
      headers,
    })
    if (!response.ok) {
      throw new Error('上傳失敗')
    }
    return response.json()
  },

  async triggerExtraction(importId: number, options: ExtractionOptions): Promise<NovelImportRecord> {
    const headers = await withAuthHeader()
    headers.set('Content-Type', 'application/json')
    const response = await fetch(`${IMPORT_BASE}/extract/${importId}`, {
      method: 'POST',
      headers,
      body: JSON.stringify(options),
    })
    if (!response.ok) {
      throw new Error('拆解觸發失敗')
    }
    return response.json()
  },

  async getExtractionResult(importId: number): Promise<NovelImportRecord> {
    const headers = await withAuthHeader()
    const response = await fetch(`${IMPORT_BASE}/extractions/${importId}`, { headers })
    if (!response.ok) {
      throw new Error('取得拆解結果失敗')
    }
    return response.json()
  },

  async getImportHistory(): Promise<NovelImportRecord[]> {
    const headers = await withAuthHeader()
    const response = await fetch(`${IMPORT_BASE}/history`, { headers })
    if (!response.ok) {
      throw new Error('取得導入記錄失敗')
    }
    return response.json()
  },

  async previewPlan(importId: number, options: ExtractionOptions): Promise<ExtractionPlanPreview> {
    const headers = await withAuthHeader()
    headers.set('Content-Type', 'application/json')
    const response = await fetch(`${IMPORT_BASE}/plan/${importId}`, {
      method: 'POST',
      headers,
      body: JSON.stringify(options),
    })
    if (!response.ok) {
      throw new Error('取得拆解計畫失敗')
    }
    return response.json()
  },

  async cancelImport(importId: number): Promise<NovelImportRecord> {
    const headers = await withAuthHeader()
    const response = await fetch(`${IMPORT_BASE}/cancel/${importId}`, {
      method: 'POST',
      headers,
    })
    if (!response.ok) {
      throw new Error('停止拆解失敗')
    }
    return response.json()
  },

  async clearPartial(importId: number): Promise<NovelImportRecord> {
    const headers = await withAuthHeader()
    const response = await fetch(`${IMPORT_BASE}/partial/${importId}`, {
      method: 'DELETE',
      headers,
    })
    if (!response.ok) {
      throw new Error('清除半成品失敗')
    }
    return response.json()
  },
}
