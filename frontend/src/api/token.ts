import router from '@/router'
import { useAuthStore } from '@/stores/auth'
import { API_BASE_URL, API_PREFIX } from './novel'

const BASE_URL = `${API_BASE_URL}${API_PREFIX}/tokens`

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

export interface TokenEstimateRequestPayload {
  project_id?: string
  chapter_id?: number | null
  provider?: string | null
  model: string
  prompt_chars: number
  context_chars?: number[]
  persona_overhead_tokens?: number
  expected_output_words?: number
  actual_prompt_tokens?: number | null
  actual_completion_tokens?: number | null
}

export interface TokenBudgetSnapshot {
  project_spent: number
  project_budget?: number | null
  project_ratio?: number | null
  monthly_spent: number
  monthly_budget?: number | null
  monthly_ratio?: number | null
}

export interface TokenSavingsStats {
  samples: number
  json_chars: number
  toon_chars: number
  delta_chars: number
  delta_percent: number
}

export interface TokenEstimate {
  enabled: boolean
  provider: string
  model: string
  prompt_tokens: number
  context_tokens: number
  completion_tokens: number
  total_tokens: number
  cost: number
  currency: string
  warnings: string[]
  downgrade_hint?: string | null
  context_limit: number
  budget?: TokenBudgetSnapshot | null
}

export interface TokenUsagePayload {
  project_id: string
  chapter_id?: number | null
  provider: string
  model: string
  prompt_tokens: number
  completion_tokens: number
  context_tokens?: number
  cost_override?: number
  metadata?: Record<string, any>
}

export interface TokenUsageRecord {
  id: number
  project_id: string
  chapter_id?: number | null
  provider: string
  model: string
  prompt_tokens: number
  completion_tokens: number
  total_tokens: number
  cost: number
  currency: string
  metadata?: Record<string, any>
  occurred_at: string
  created_at: string
  stage?: string
}

export interface TokenUsageSummary {
  total_cost: number
  total_tokens: number
  records: number
  monthly_cost: number
  monthly_tokens: number
  budget?: TokenBudgetSnapshot | null
  context_savings?: TokenSavingsStats | null
  stage_breakdown?: Record<string, { cost: number; tokens: number; records: number }>
}

export interface UsageQuery {
  project_id?: string
  chapter_id?: number
  provider?: string
  model?: string
  stage?: string
  flow?: string
  since?: string
  limit?: number
  offset?: number
}

export const TokenAPI = {
  estimate(payload: TokenEstimateRequestPayload): Promise<TokenEstimate> {
    return request(`${BASE_URL}/estimate`, {
      method: 'POST',
      body: JSON.stringify({
        ...payload,
        context_chars: payload.context_chars ?? []
      })
    })
  },

  recordUsage(payload: TokenUsagePayload): Promise<TokenUsageRecord> {
    return request(`${BASE_URL}/usage`, {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  },

  async listUsage(query: UsageQuery = {}): Promise<{ items: TokenUsageRecord[]; total: number }> {
    const params = new URLSearchParams()
    if (query.project_id) params.set('project_id', query.project_id)
    if (query.chapter_id !== undefined) params.set('chapter_id', String(query.chapter_id))
    if (query.provider) params.set('provider', query.provider)
    if (query.model) params.set('model', query.model)
    if (query.stage) params.set('stage', query.stage)
    if (query.flow) params.set('flow', query.flow)
    if (query.since) params.set('since', query.since)
    if (query.limit !== undefined) params.set('limit', String(query.limit))
    if (query.offset !== undefined) params.set('offset', String(query.offset))
    const qs = params.toString()
    const suffix = qs ? `?${qs}` : ''
    return request(`${BASE_URL}/usage${suffix}`)
  },

  async exportUsage(
    projectId: string,
    limit = 1000,
    format: 'csv' | 'json' = 'csv',
    since?: string,
    stage?: string,
    flow?: string,
  ): Promise<Blob | any> {
    const params = new URLSearchParams()
    params.set('project_id', projectId)
    params.set('limit', String(limit))
    params.set('format', format)
    if (since) params.set('since', since)
    if (stage) params.set('stage', stage)
    if (flow) params.set('flow', flow)
    const qs = params.toString()
    const url = `${BASE_URL}/export?${qs}`
    const authStore = useAuthStore()
    const headers = new Headers()
    if (authStore.isAuthenticated && authStore.token) {
      headers.set('Authorization', `Bearer ${authStore.token}`)
    }
    const resp = await fetch(url, { headers })
    if (!resp.ok) {
      const err = await resp.text()
      throw new Error(err || `匯出失敗：${resp.status}`)
    }
    if (format === 'json') {
      return await resp.json()
    }
    return await resp.blob()
  },

  async summary(projectId?: string): Promise<TokenUsageSummary> {
    const params = new URLSearchParams()
    if (projectId) params.set('project_id', projectId)
    const qs = params.toString()
    const suffix = qs ? `?${qs}` : ''
    return request(`${BASE_URL}/summary${suffix}`)
  }
}
