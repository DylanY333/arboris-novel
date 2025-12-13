import { API_BASE_URL, API_PREFIX } from './novel'

const BASE_URL = `${API_BASE_URL}${API_PREFIX}/batch-jobs`

const withAuthHeader = async () => {
  const { useAuthStore } = await import('@/stores/auth')
  const authStore = useAuthStore()
  const headers = new Headers()
  if (authStore.token) {
    headers.set('Authorization', `Bearer ${authStore.token}`)
  }
  return headers
}

export interface BatchJob {
  id: number
  job_type: 'novel' | 'material'
  status: string
  total_items: number
  processed_items: number
  success_count: number
  fail_count: number
  target_options?: Record<string, any>
  created_at: string
  updated_at: string
  started_at?: string
  finished_at?: string
}

export interface BatchJobItem {
  id: number
  sequence_no: number
  filename: string
  status: string
  result_reference?: string | null
  error_message?: string | null
  started_at?: string | null
  finished_at?: string | null
  created_at: string
  updated_at: string
}

export interface BatchJobDetail extends BatchJob {
  items: BatchJobItem[]
}

export interface BatchJobCreatePayload {
  job_type: 'novel' | 'material'
  target_options?: Record<string, any>
}

export const batchJobAPI = {
  async create(payload: BatchJobCreatePayload): Promise<BatchJob> {
    const headers = await withAuthHeader()
    headers.set('Content-Type', 'application/json')
    const response = await fetch(BASE_URL, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) {
      throw new Error('建立批次任務失敗')
    }
    return response.json()
  },

  async list(): Promise<BatchJob[]> {
    const headers = await withAuthHeader()
    const response = await fetch(BASE_URL, { headers })
    if (!response.ok) {
      throw new Error('取得批次任務列表失敗')
    }
    return response.json()
  },

  async detail(jobId: number): Promise<BatchJobDetail> {
    const headers = await withAuthHeader()
    const response = await fetch(`${BASE_URL}/${jobId}`, { headers })
    if (!response.ok) {
      throw new Error('取得批次任務詳情失敗')
    }
    return response.json()
  },

  async addItem(jobId: number, file: File): Promise<BatchJobDetail> {
    const headers = await withAuthHeader()
    const formData = new FormData()
    formData.append('file', file)
    const response = await fetch(`${BASE_URL}/${jobId}/items`, {
      method: 'POST',
      headers,
      body: formData,
    })
    if (!response.ok) {
      throw new Error('批次任務新增檔案失敗')
    }
    return response.json()
  },

  async cancel(jobId: number): Promise<BatchJob> {
    const headers = await withAuthHeader()
    const response = await fetch(`${BASE_URL}/${jobId}/cancel`, {
      method: 'POST',
      headers,
    })
    if (!response.ok) {
      throw new Error('取消批次任務失敗')
    }
    return response.json()
  },
}
