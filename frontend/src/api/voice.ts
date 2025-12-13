import { API_BASE_URL, API_PREFIX } from './novel'

const BASE = `${API_BASE_URL}${API_PREFIX}/voice`

const withAuthHeader = async () => {
  const { useAuthStore } = await import('@/stores/auth')
  const authStore = useAuthStore()
  const headers = new Headers()
  if (authStore.token) {
    headers.set('Authorization', `Bearer ${authStore.token}`)
  }
  headers.set('Content-Type', 'application/json')
  return headers
}

export interface VoiceIntentRequest {
  transcript: string
  project_id?: string | null
  chapter_id?: number | null
  cursor_hint?: Record<string, any> | null
}

export interface VoiceIntent {
  intent_type: 'rewrite_span' | 'insert_text' | 'ask_advice' | 'move_cursor' | 'unknown'
  target?: Record<string, any> | null
  suggestion?: string | null
  extra?: Record<string, any> | null
}

export const voiceAPI = {
  async parseIntent(payload: VoiceIntentRequest): Promise<VoiceIntent> {
    const headers = await withAuthHeader()
    const res = await fetch(`${BASE}/intent`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload)
    })
    if (!res.ok) {
      throw new Error('解析語音意圖失敗')
    }
    return res.json()
  }
}
