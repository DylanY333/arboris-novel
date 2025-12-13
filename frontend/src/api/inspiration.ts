import router from '@/router'
import { useAuthStore } from '@/stores/auth'
import { API_BASE_URL, API_PREFIX } from './novel'

const BASE_URL = `${API_BASE_URL}${API_PREFIX}/inspiration`
const CREATIVE_BASE_URL = `${API_BASE_URL}${API_PREFIX}/creative`

const authHeaders = (options: RequestInit = {}) => {
  const authStore = useAuthStore()
  const headers = new Headers({
    'Content-Type': 'application/json',
    ...(options?.headers || {})
  })

  if (authStore.isAuthenticated && authStore.token) {
    headers.set('Authorization', `Bearer ${authStore.token}`)
  }
  return { headers, authStore }
}

const request = async (path: string, options: RequestInit = {}) => {
  const { headers, authStore } = authHeaders(options)

  const response = await fetch(`${BASE_URL}${path}`, { ...options, headers })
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

const creativeRequest = async (path: string, options: RequestInit = {}) => {
  const { headers, authStore } = authHeaders(options)
  const response = await fetch(`${CREATIVE_BASE_URL}${path}`, { ...options, headers })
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

export interface InspirationGeneratePayload {
  project_id?: string
  seed_text: string
  scope?: 'world' | 'character' | 'skill' | 'item' | 'geo' | 'faction'
  strictness?: number
  tags?: string[]
  context?: string | null
  persona?: string | null
  include_resources?: boolean
  include_materials?: boolean
}

export interface WorldSeed {
  energy: string
  religion: string
  politics: string
  climate: string
  technology: string
  time_rules: string
}

export interface Archetype {
  name: string
  motivation: string
  flaw: string
  trauma: string
  arc_start: string
}

export interface SkillBranch {
  name: string
  cost: string
  unlock: string
  counter: string
}

export interface SkillTree {
  core_system: string
  branches: SkillBranch[]
}

export interface GeoAsset {
  name: string
  description: string
  symbolism: string
  hazards: string
}

export interface Artifact {
  name: string
  origin: string
  ability: string
  limitation: string
}

export interface Faction {
  name: string
  doctrine: string
  goal: string
  weakness: string
}

export interface ResourceSummary {
  name: string
  type?: string | null
  summary?: string | null
  tags?: string[]
}

export interface MaterialSummary {
  title: string
  summary?: string | null
  tags?: string[]
}

export interface InspirationDraftResponse {
  seed_text: string
  scope: string
  strictness: number
  world_seed: WorldSeed
  archetypes: Archetype[]
  skill_tree: SkillTree
  geo_assets: GeoAsset[]
  artifacts: Artifact[]
  factions: Faction[]
  resource_context?: ResourceSummary[]
  material_context?: MaterialSummary[]
  generated_at: string
}

export interface InspirationEvaluatePayload {
  seed_text: string
  scope?: string
  summary?: string | null
  project_id?: string
}

export interface IdeaEvaluation {
  novelty: number
  consistency: number
  coherence: number
  usability: number
  comments: string[]
  decided_by_council: boolean
  suggested_action?: string | null
}

export interface AdoptDraftPayload {
  project_id: string
  draft: InspirationDraftResponse
}

export interface CreativeNode {
  id: number
  project_id: string
  name: string
  type: string
  summary?: string | null
  payload_json?: Record<string, any> | null
  version: number
  parent_id?: number | null
  created_at: string
  updated_at: string
}

export interface CreativeEdge {
  id: number
  project_id: string
  src_id: number
  dst_id: number
  rel: string
  weight?: number | null
  note?: string | null
  created_at: string
}

export interface CreativeBranchPayload {
  project_id: string
  node_id: number
  name?: string
  summary?: string | null
  payload_json?: Record<string, any> | null
}

export interface IdeaEvaluationRecord extends IdeaEvaluation {
  id: number
  project_id: string
  node_id?: number | null
  created_at: string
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

export interface ScenarioTemplate {
  id?: number
  inspiration_id?: number | null
  title: string
  summary?: string | null
  roles?: Record<string, any> | null
  conflict?: string | null
  meta?: Record<string, any> | null
  created_at?: string
}

export interface InspirationCapturePayload {
  source_type: 'wechat_video' | 'douyin_video' | 'public_article' | 'other'
  source_url?: string | null
  raw_text: string
  tags?: string[]
}

export interface InspirationCaptureResult {
  inspiration_id: number
  highlights: HighlightNode[]
  templates: ScenarioTemplate[]
}

export const InspirationAPI = {
  generateDraft(payload: InspirationGeneratePayload): Promise<InspirationDraftResponse> {
    return request('/generate', {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  },

  evaluateIdea(payload: InspirationEvaluatePayload): Promise<IdeaEvaluation> {
    return request('/evaluate', {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  },

  adoptDraft(payload: AdoptDraftPayload): Promise<CreativeNode[]> {
    return request('/adopt', {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  },

  fetchCreativeNodes(projectId: string, params?: { types?: string[]; limit?: number; offset?: number }): Promise<CreativeNode[]> {
    const query = new URLSearchParams({ project_id: projectId })
    if (params?.types?.length) {
      query.set('types', params.types.join(','))
    }
    if (typeof params?.limit === 'number') {
      query.set('limit', String(params.limit))
    }
    if (typeof params?.offset === 'number') {
      query.set('offset', String(params.offset))
    }
    return creativeRequest(`/nodes?${query.toString()}`)
  },

  branchNode(payload: CreativeBranchPayload): Promise<CreativeNode> {
    return creativeRequest('/branch', {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  },

  fetchEvaluationLogs(projectId: string, params?: { limit?: number; offset?: number }): Promise<IdeaEvaluationRecord[]> {
    const query = new URLSearchParams({ project_id: projectId })
    if (typeof params?.limit === 'number') {
      query.set('limit', String(params.limit))
    }
    if (typeof params?.offset === 'number') {
      query.set('offset', String(params.offset))
    }
    return creativeRequest(`/evaluations?${query.toString()}`)
  },

  fetchCreativeEdges(projectId: string, rel?: string): Promise<CreativeEdge[]> {
    const query = new URLSearchParams({ project_id: projectId })
    if (rel) query.set('rel', rel)
    return creativeRequest(`/edges?${query.toString()}`)
  },

  linkEdges(payload: { project_id: string; src_id: number; dst_id: number; rel: string; weight?: number; note?: string }): Promise<CreativeEdge> {
    return creativeRequest('/edges', {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  },

  capture(payload: InspirationCapturePayload): Promise<InspirationCaptureResult> {
    return request('/capture', {
      method: 'POST',
      body: JSON.stringify(payload)
    })
  },

  fetchCapture(inspirationId: number): Promise<InspirationCaptureResult> {
    return request(`/${inspirationId}`)
  }
}
