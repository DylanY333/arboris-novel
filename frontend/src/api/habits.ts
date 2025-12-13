import { API_BASE_URL, API_PREFIX } from './novel'

const BASE = `${API_BASE_URL}${API_PREFIX}/habits`

const withAuthHeader = async () => {
  const { useAuthStore } = await import('@/stores/auth')
  const authStore = useAuthStore()
  const headers = new Headers()
  if (authStore.token) {
    headers.set('Authorization', `Bearer ${authStore.token}`)
  }
  return headers
}

export interface MonthlyReport {
  user_id: number
  month: string
  summary: Record<string, any>
  created_at?: string
}

export const habitsAPI = {
  async fetchMonthlyReport(month?: string): Promise<MonthlyReport> {
    const headers = await withAuthHeader()
    const query = month ? `?month=${encodeURIComponent(month)}` : ''
    const res = await fetch(`${BASE}/report${query}`, { headers })
    if (!res.ok) {
      throw new Error('取得月報失敗')
    }
    return res.json()
  }
}
