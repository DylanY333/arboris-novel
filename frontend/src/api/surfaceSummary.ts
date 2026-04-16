import { useAuthStore } from '@/stores/auth'
import router from '@/router'
import { API_BASE_URL } from './admin'

const request = async <T>(path: string, options: RequestInit = {}): Promise<T> => {
  const authStore = useAuthStore()
  const headers = new Headers({
    'Content-Type': 'application/json',
    ...options.headers,
  })

  if (authStore.isAuthenticated && authStore.token) {
    headers.set('Authorization', `Bearer ${authStore.token}`)
  }

  const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers })

  if (response.status === 401) {
    authStore.logout()
    await router.push('/login')
    throw new Error('会话已过期，请重新登录')
  }

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}))
    throw new Error(errorData.detail || `请求失败，状态码: ${response.status}`)
  }

  return response.json() as Promise<T>
}

export interface ResumeTarget {
  project_id: string
  chapter_id?: number | null
  route_name?: string | null
  path: string
  label: string
  source: string
}

export interface HomeRecentProject {
  id: string
  title: string
  status: string
  updated_at?: string | null
}

export interface HomeRecentSnapshot {
  snapshot_id: string
  created_at: string
  producer_task_id: string
  relative_path: string
  project_id?: string | null
  chapter_id?: number | null
  route_hint?: string | null
}

export interface HomeSurfaceFlags {
  dashboard: boolean
  chat_assistant: boolean
  novel_workspace: boolean
  resource_planner: boolean
  character_center: boolean
  material_library: boolean
  token_dashboard: boolean
  model_council: boolean
  highlight_library: boolean
  story_graph_tools: boolean
}

export interface UpdateLogSummary {
  id: number
  content: string
  created_at: string
  created_by?: string | null
  is_pinned: boolean
}

export interface HomeSummary {
  resume_target?: ResumeTarget | null
  recent_projects: HomeRecentProject[]
  recent_snapshots: HomeRecentSnapshot[]
  update_logs: UpdateLogSummary[]
  surface_flags: HomeSurfaceFlags
}

export interface DashboardImportItem {
  id: number
  filename: string
  extraction_status: string
  created_at?: string | null
  progress_percent: number
}

export interface DashboardBatchJobItem {
  id: number
  job_type: string
  status: string
  created_at?: string | null
  total_items: number
  processed_items: number
}

export interface DashboardSummary {
  llm_config_ready: boolean
  latest_imports: DashboardImportItem[]
  active_batch_jobs: DashboardBatchJobItem[]
  rag_debug_v3_available: boolean
  story_engine_available: boolean
  writing_desk_available: boolean
  settings_available: boolean
  import_tools_available: boolean
}

export const getHomeSummary = () => request<HomeSummary>('/api/home/summary')
export const getDashboardSummary = () => request<DashboardSummary>('/api/dashboard/summary')
