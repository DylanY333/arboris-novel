import { API_BASE_URL, API_PREFIX } from './novel'
import { useAuthStore } from '@/stores/auth'
import router from '@/router'

const BASE_URL = `${API_BASE_URL}${API_PREFIX}/council`

const request = async (path: string, options: RequestInit = {}) => {
  const authStore = useAuthStore()
  const headers = new Headers({
    'Content-Type': 'application/json',
    ...options.headers,
  })
  if (authStore.token) {
    headers.set('Authorization', `Bearer ${authStore.token}`)
  }
  const response = await fetch(`${BASE_URL}${path}`, { ...options, headers })
  if (response.status === 401) {
    authStore.logout()
    router.push('/login')
    throw new Error('會話已過期，請重新登入')
  }
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    throw new Error(errorData.detail || `請求失敗：${response.status}`)
  }
  return response.json()
}

export interface CouncilAskPayload {
  project_id: string
  chapter_id?: number | null
  topic: string
  prompt_chars: number
  expected_output_words: number
  context_chars?: number[]
  persona_overhead_tokens?: number
  provider?: string | null
  model?: string | null
}

export interface CouncilRunPayload extends CouncilAskPayload {
  session_mode?: string
  decision?: string | null
  briefing?: Record<string, unknown> | null
  amendments?: Record<string, unknown> | null
  critiques?: Record<string, unknown> | null
  votes?: Record<string, unknown> | null
  shadow_test?: Record<string, unknown> | null
  patch?: Record<string, unknown> | null
}

export interface CouncilEstimate {
  enabled: boolean
  warnings: string[]
  estimate: {
    total_tokens: number
    cost: number
    currency: string
    prompt_tokens: number
    completion_tokens: number
  } | null
}

export interface CouncilLogItem {
  id: number
  project_id: string
  chapter_id?: number | null
  topic: string
  decision?: string | null
  cost: number
  token_prompt: number
  token_completion: number
  created_at: string
}

export interface CouncilLogResponse {
  items: CouncilLogItem[]
  total: number
}

export const CouncilAPI = {
  preview(payload: CouncilAskPayload): Promise<CouncilEstimate> {
    return request('/ask', { method: 'POST', body: JSON.stringify(payload) })
  },
  run(payload: CouncilRunPayload): Promise<CouncilLogItem> {
    return request('/run', { method: 'POST', body: JSON.stringify(payload) })
  },
  listLogs(projectId: string, chapterId?: number | null, limit = 10, offset = 0): Promise<CouncilLogResponse> {
    const params = new URLSearchParams({ project_id: projectId, limit: String(limit), offset: String(offset) })
    if (chapterId) {
      params.set('chapter_id', String(chapterId))
    }
    return request(`/logs?${params.toString()}`, { method: 'GET' })
  },
}
