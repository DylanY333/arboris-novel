import { API_BASE_URL, API_PREFIX } from './novel'

const BASE = `${API_BASE_URL}${API_PREFIX}/highlights`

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

export interface HighlightNode {
  id?: number
  inspiration_id?: number | null
  project_id?: string | null
  chapter_id?: number | null
  type: string
  text: string
  strength?: number | null
  meta?: Record<string, any> | null
  created_at?: string
}

export const highlightAPI = {
  async extractForChapter(chapterId: number): Promise<HighlightNode[]> {
    const headers = await withAuthHeader()
    const res = await fetch(`${BASE}/extract`, {
      method: 'POST',
      headers,
      body: JSON.stringify({ chapter_id: chapterId })
    })
    if (!res.ok) {
      throw new Error('抽取高光失敗')
    }
    return res.json()
  },

  async fetchByChapter(chapterId: number): Promise<HighlightNode[]> {
    const headers = await withAuthHeader()
    const res = await fetch(`${BASE}/by_chapter?chapter_id=${chapterId}`, { headers })
    if (!res.ok) {
      throw new Error('讀取高光失敗')
    }
    return res.json()
  }
}
