import router from '@/router'
import { useAuthStore } from '@/stores/auth'
import { API_BASE_URL, API_PREFIX } from './novel'

const BASE_URL = `${API_BASE_URL}${API_PREFIX}/context`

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

export interface ContextPacket {
  project_id: string
  packet: {
    query: string
    chunks: Array<Record<string, any>>
    summaries: Array<Record<string, any>>
  }
}

export const ContextAPI = {
  async getPacket(projectId: string, query: string, topKChunks = 5, topKSummaries = 5): Promise<ContextPacket> {
    const params = new URLSearchParams({
      project_id: projectId,
      query,
      top_k_chunks: String(topKChunks),
      top_k_summaries: String(topKSummaries)
    })
    return request(`${BASE_URL}/packet?${params.toString()}`)
  }
}
