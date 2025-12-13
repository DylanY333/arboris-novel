import { API_BASE_URL, API_PREFIX } from './novel'
import { useAuthStore } from '@/stores/auth'
import router from '@/router'

const CHAT_BASE = `${API_BASE_URL}${API_PREFIX}/chat`

const withAuthHeaders = () => {
  const authStore = useAuthStore()
  const headers = new Headers({
    'Content-Type': 'application/json',
  })
  if (authStore.token) {
    headers.set('Authorization', `Bearer ${authStore.token}`)
  }
  return { headers, authStore }
}

const handleResponse = async (response: Response, authStore: ReturnType<typeof useAuthStore>) => {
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

export interface ChatAssistantPayload {
  project_id?: string
  chapter_id?: number | null
  message: string
}

export interface ChatAssistantResult {
  intent: string
  summary: string
  payload: Record<string, any>
}

export const ChatAssistantAPI = {
  async execute(payload: ChatAssistantPayload): Promise<ChatAssistantResult> {
    const { headers, authStore } = withAuthHeaders()
    const response = await fetch(`${CHAT_BASE}/execute`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
    })
    return handleResponse(response, authStore)
  },
}
