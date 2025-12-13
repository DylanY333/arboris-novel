import router from '@/router'
import { useAuthStore } from '@/stores/auth'
import { API_BASE_URL, API_PREFIX } from './novel'

const BASE_URL = `${API_BASE_URL}${API_PREFIX}/resource-binder`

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

export interface ResourcePlanItem {
  resource_id?: number
  title: string
  subtitle?: string
  summary?: string
  evidence?: string
  tags?: string[]
  metadata?: Record<string, any>
}

export interface ResourcePlanTokenStats {
  json_chars: number
  toon_chars: number
  delta_chars: number
  delta_percent: number
}

export interface ResourcePlanResponse {
  id: number
  project_id: string
  chapter_id?: number | null
  source: string
  cast: ResourcePlanItem[]
  locations: ResourcePlanItem[]
  props: ResourcePlanItem[]
  rules: ResourcePlanItem[]
  quotes: ResourcePlanItem[]
  missing_categories: string[]
  resource_request?: string | null
  notes?: string | null
  toon_packet?: string | null
  token_stats?: ResourcePlanTokenStats | null
  created_at: string
  updated_at: string
}

export interface GeneratePlanPayload {
  project_id: string
  chapter_id?: number | null
  chapter_number?: number | null
  chapter_title?: string | null
  outline_hint?: string | null
  focus_characters?: number[]
  include_material_ids?: number[]
  force_refresh?: boolean
}

export const ResourcePlanAPI = {
  async getPlan(projectId: string, chapterId?: number | null): Promise<ResourcePlanResponse> {
    const params = new URLSearchParams({ project_id: projectId })
    if (chapterId !== undefined && chapterId !== null) {
      params.set('chapter_id', String(chapterId))
    }
    return request(`${BASE_URL}/plan?${params.toString()}`)
  },

  async generatePlan(payload: GeneratePlanPayload): Promise<ResourcePlanResponse> {
    return request(`${BASE_URL}/plan`, {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  }
}
