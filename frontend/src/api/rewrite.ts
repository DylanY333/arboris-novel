import { API_BASE_URL, API_PREFIX } from './novel'

const BASE = `${API_BASE_URL}${API_PREFIX}/rewrite`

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

export interface RewriteSuggestion {
  id: string
  text: string
  style?: string | null
  reason?: string | null
}

export interface RewriteSuggestionResponse {
  history_id: number
  suggestions: RewriteSuggestion[]
}

export interface RewriteRequest {
  project_id?: string | null
  chapter_id?: number | null
  paragraph_index?: number | null
  sentence_index?: number | null
  char_range?: number[] | null
  source_text: string
  style_hint?: string | null
  n_suggestions?: number
}

export interface RewriteApplyPayload {
  history_id: number
  suggestion_id: string
}

export const rewriteAPI = {
  async fetchSuggestions(payload: RewriteRequest): Promise<RewriteSuggestionResponse> {
    const headers = await withAuthHeader()
    const res = await fetch(`${BASE}/suggestions`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload)
    })
    if (!res.ok) {
      throw new Error('獲取改寫建議失敗')
    }
    return res.json()
  },

  async applySuggestion(payload: RewriteApplyPayload): Promise<void> {
    const headers = await withAuthHeader()
    const res = await fetch(`${BASE}/apply`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload)
    })
    if (!res.ok) {
      throw new Error('套用改寫失敗')
    }
  }
}
