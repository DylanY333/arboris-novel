import router from '@/router'
import { useAuthStore } from '@/stores/auth'
import { API_BASE_URL, API_PREFIX } from './novel'

const BASE_URL = `${API_BASE_URL}${API_PREFIX}`

const request = async (url: string, options: RequestInit = {}) => {
  const authStore = useAuthStore()
  const headers = new Headers({
    'Content-Type': 'application/json',
    ...options.headers,
  })

  if (authStore.isAuthenticated && authStore.token) {
    headers.set('Authorization', `Bearer ${authStore.token}`)
  }

  const resp = await fetch(url, { ...options, headers })
  if (resp.status === 401) {
    authStore.logout()
    router.push('/login')
    throw new Error('會話已過期，請重新登入')
  }
  if (!resp.ok) {
    const body = await resp.json().catch(() => ({}))
    throw new Error(body.detail || `請求失敗：${resp.status}`)
  }
  return resp.json()
}

export interface RelationEdge {
  id: number
  project_id: string
  chapter_id?: number | null
  source_name: string
  target_name: string
  relation_type: string
  intensity: number
  sentiment?: string | null
  summary?: string | null
  metadata?: Record<string, any> | null
  created_at: string
  updated_at: string
}

export interface PlotNode {
  id: number
  project_id: string
  chapter_id?: number | null
  title: string
  summary?: string | null
  node_type?: string | null
  sequence_label?: string | null
  storyline?: string | null
  time_marker?: string | null
  metadata?: Record<string, any> | null
  created_at: string
}

export interface PlotEdge {
  id: number
  project_id: string
  src_id: number
  dst_id: number
  rel: string
  weight: number
  note?: string | null
  metadata?: Record<string, any> | null
  created_at: string
}

export interface StorylineMap {
  id: number
  project_id: string
  chapter_id?: number | null
  storyline: string
  summary?: string | null
  metadata?: Record<string, any> | null
  created_at: string
}

export interface RelationsResponse {
  relations: RelationEdge[]
}

export interface PlotGraphResponse {
  nodes: PlotNode[]
  edges: PlotEdge[]
  storylines: StorylineMap[]
}

export interface StorylineListResponse {
  storylines: StorylineMap[]
}

const buildQuery = (params: Record<string, string | number | undefined | null>) => {
  const qp = new URLSearchParams()
  Object.entries(params).forEach(([k, v]) => {
    if (v !== undefined && v !== null && v !== '') qp.set(k, String(v))
  })
  const qs = qp.toString()
  return qs ? `?${qs}` : ''
}

export const DramaticAPI = {
  getRelations(projectId: string, chapterId?: number | null): Promise<RelationsResponse> {
    const qs = buildQuery({ project_id: projectId, chapter_id: chapterId })
    return request(`${BASE_URL}/relations/graph${qs}`)
  },
  getPlotGraph(projectId: string, chapterId?: number | null): Promise<PlotGraphResponse> {
    const qs = buildQuery({ project_id: projectId, chapter_id: chapterId })
    return request(`${BASE_URL}/plot/graph${qs}`)
  },
  getRelationsTimeline(projectId: string): Promise<RelationsResponse> {
    const qs = buildQuery({ project_id: projectId })
    return request(`${BASE_URL}/relations/timeline${qs}`)
  },
  getStorylines(projectId: string): Promise<StorylineListResponse> {
    const qs = buildQuery({ project_id: projectId })
    return request(`${BASE_URL}/plot/storylines${qs}`)
  },
}
