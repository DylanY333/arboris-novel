import router from '@/router'
import { useAuthStore } from '@/stores/auth'
import { API_BASE_URL, API_PREFIX } from './novel'

const BASE_URL = `${API_BASE_URL}${API_PREFIX}/orchestrator`

const request = async (url: string, options: RequestInit = {}) => {
  const authStore = useAuthStore()
  const headers = new Headers({
    'Content-Type': 'application/json',
    ...options.headers
  })

  if (authStore.isAuthenticated && authStore.token) {
    headers.set('Authorization', `Bearer ${authStore.token}`)
  }

  const response = await fetch(url, { ...options, headers })
  if (response.status === 401) {
    authStore.logout()
    router.push('/login')
    throw new Error('会话已过期，请重新登录')
  }
  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    throw new Error(errorData.detail || `请求失败：${response.status}`)
  }
  return response.json()
}

export interface OrchestratorRunPayload {
  project_id: string
  chapter_id?: number | null
  prompt?: string
  mode?: string
  [key: string]: any
}

export interface OrchestratorRunResult {
  content?: string
  metadata?: Record<string, any>
}

export const OrchestratorAPI = {
  async run(payload: OrchestratorRunPayload): Promise<OrchestratorRunResult> {
    return request(`${BASE_URL}/run`, {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  }
}
