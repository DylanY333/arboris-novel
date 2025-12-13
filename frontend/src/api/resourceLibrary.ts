import { API_BASE_URL, API_PREFIX } from './novel'

const RESOURCE_BASE = `${API_BASE_URL}${API_PREFIX}/resources`

export type ResourceType = 'character' | 'world_setting' | 'event' | 'organization' | 'artifact'

export interface GlobalCharacterPayload {
  name: string
  identity?: string
  personality?: string
  goals?: string
  abilities?: string
  appearance?: string
  background_story?: string
  tags?: string[]
  is_public?: boolean
  source?: string
}

export interface GlobalWorldSettingPayload {
  name: string
  description?: string
  core_rules?: string
  key_locations?: Record<string, any>
  factions?: Record<string, any>
  technology_level?: string
  magic_system?: string
  tags?: string[]
  is_public?: boolean
  source?: string
}

export interface GlobalCharacter extends GlobalCharacterPayload {
  id: number
  user_id: number
  created_at: string
  updated_at: string
}

export interface GlobalWorldSetting extends GlobalWorldSettingPayload {
  id: number
  user_id: number
  created_at: string
  updated_at: string
}

export interface GlobalEventPayload {
  name: string
  summary?: string
  time_hint?: string
  location?: string
  participants?: Record<string, any>
  impact?: string
  notes?: string
  tags?: string[]
  is_public?: boolean
  source?: string
}

export interface GlobalEvent extends GlobalEventPayload {
  id: number
  user_id: number
  created_at: string
  updated_at: string
}

export interface GlobalOrganizationPayload {
  name: string
  org_type?: string
  influence?: string
  leaders?: Record<string, any>
  goals?: string
  description?: string
  headquarters?: string
  tags?: string[]
  is_public?: boolean
  source?: string
}

export interface GlobalOrganization extends GlobalOrganizationPayload {
  id: number
  user_id: number
  created_at: string
  updated_at: string
}

export interface GlobalArtifactPayload {
  name: string
  category?: string
  abilities?: string
  limitations?: string
  origin?: string
  description?: string
  tags?: string[]
  is_public?: boolean
  source?: string
}

export interface GlobalArtifact extends GlobalArtifactPayload {
  id: number
  user_id: number
  created_at: string
  updated_at: string
}

export interface ProjectResourceLink {
  id: number
  project_id: string
  resource_type: ResourceType
  resource_id: number
  link_mode: 'copy' | 'reference'
  local_data?: Record<string, any>
  created_at: string
}

const withAuthHeader = async () => {
  const { useAuthStore } = await import('@/stores/auth')
  const authStore = useAuthStore()
  const headers = new Headers({ 'Content-Type': 'application/json' })
  if (authStore.token) {
    headers.set('Authorization', `Bearer ${authStore.token}`)
  }
  return headers
}

const buildQuery = (params: Record<string, any>) => {
  const query = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value === undefined || value === null) return
    if (Array.isArray(value)) {
      value.forEach((item) => query.append(key, String(item)))
    } else {
      query.set(key, String(value))
    }
  })
  const queryString = query.toString()
  return queryString ? `?${queryString}` : ''
}

export const resourceLibraryAPI = {
  // 角色庫
  async createCharacter(payload: GlobalCharacterPayload): Promise<GlobalCharacter> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/characters`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) throw new Error('建立角色失敗')
    return response.json()
  },

  async getCharacters(params: { is_public?: boolean; tags?: string[]; search?: string }) {
    const headers = await withAuthHeader()
    const response = await fetch(
      `${RESOURCE_BASE}/characters${buildQuery(params)}`,
      { headers }
    )
    if (!response.ok) throw new Error('讀取角色失敗')
    return response.json()
  },

  async updateCharacter(id: number, payload: GlobalCharacterPayload): Promise<GlobalCharacter> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/characters/${id}`, {
      method: 'PUT',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) throw new Error('更新角色失敗')
    return response.json()
  },

  async deleteCharacter(id: number): Promise<void> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/characters/${id}`, {
      method: 'DELETE',
      headers,
    })
    if (!response.ok) throw new Error('刪除角色失敗')
  },

  // 世界觀庫
  async createWorldSetting(payload: GlobalWorldSettingPayload): Promise<GlobalWorldSetting> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/world-settings`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) throw new Error('建立世界觀失敗')
    return response.json()
  },

  async getWorldSettings(params: { is_public?: boolean; tags?: string[]; search?: string }) {
    const headers = await withAuthHeader()
    const response = await fetch(
      `${RESOURCE_BASE}/world-settings${buildQuery(params)}`,
      { headers }
    )
    if (!response.ok) throw new Error('讀取世界觀失敗')
    return response.json()
  },

  async updateWorldSetting(id: number, payload: GlobalWorldSettingPayload): Promise<GlobalWorldSetting> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/world-settings/${id}`, {
      method: 'PUT',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) throw new Error('更新世界觀失敗')
    return response.json()
  },

  async deleteWorldSetting(id: number): Promise<void> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/world-settings/${id}`, {
      method: 'DELETE',
      headers,
    })
    if (!response.ok) throw new Error('刪除世界觀失敗')
  },

  // 事件庫
  async createEvent(payload: GlobalEventPayload): Promise<GlobalEvent> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/events`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) throw new Error('建立事件失敗')
    return response.json()
  },

  async getEvents(params: { is_public?: boolean; tags?: string[]; search?: string }) {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/events${buildQuery(params)}`, { headers })
    if (!response.ok) throw new Error('讀取事件失敗')
    return response.json()
  },

  async updateEvent(id: number, payload: GlobalEventPayload): Promise<GlobalEvent> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/events/${id}`, {
      method: 'PUT',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) throw new Error('更新事件失敗')
    return response.json()
  },

  async deleteEvent(id: number): Promise<void> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/events/${id}`, {
      method: 'DELETE',
      headers,
    })
    if (!response.ok) throw new Error('刪除事件失敗')
  },

  // 組織庫
  async createOrganization(payload: GlobalOrganizationPayload): Promise<GlobalOrganization> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/organizations`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) throw new Error('建立組織失敗')
    return response.json()
  },

  async getOrganizations(params: { is_public?: boolean; tags?: string[]; search?: string }) {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/organizations${buildQuery(params)}`, { headers })
    if (!response.ok) throw new Error('讀取組織失敗')
    return response.json()
  },

  async updateOrganization(id: number, payload: GlobalOrganizationPayload): Promise<GlobalOrganization> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/organizations/${id}`, {
      method: 'PUT',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) throw new Error('更新組織失敗')
    return response.json()
  },

  async deleteOrganization(id: number): Promise<void> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/organizations/${id}`, {
      method: 'DELETE',
      headers,
    })
    if (!response.ok) throw new Error('刪除組織失敗')
  },

  // 神器庫
  async createArtifact(payload: GlobalArtifactPayload): Promise<GlobalArtifact> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/artifacts`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) throw new Error('建立神器失敗')
    return response.json()
  },

  async getArtifacts(params: { is_public?: boolean; tags?: string[]; search?: string }) {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/artifacts${buildQuery(params)}`, { headers })
    if (!response.ok) throw new Error('讀取神器失敗')
    return response.json()
  },

  async updateArtifact(id: number, payload: GlobalArtifactPayload): Promise<GlobalArtifact> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/artifacts/${id}`, {
      method: 'PUT',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) throw new Error('更新神器失敗')
    return response.json()
  },

  async deleteArtifact(id: number): Promise<void> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/artifacts/${id}`, {
      method: 'DELETE',
      headers,
    })
    if (!response.ok) throw new Error('刪除神器失敗')
  },

  // 專案關聯
  async linkToProject(payload: {
    project_id: string
    resource_type: ResourceType
    resource_id: number
    link_mode?: 'copy' | 'reference'
    local_data?: Record<string, any>
  }): Promise<ProjectResourceLink> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/link-to-project`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) throw new Error('關聯資源失敗')
    return response.json()
  },

  async unlinkFromProject(params: { project_id: string; resource_type?: string; resource_id?: number }) {
    const headers = await withAuthHeader()
    const url = new URL(`${RESOURCE_BASE}/link-to-project`, window.location.origin)
    url.searchParams.set('project_id', params.project_id)
    if (params.resource_type) url.searchParams.set('resource_type', params.resource_type)
    if (params.resource_id !== undefined) url.searchParams.set('resource_id', String(params.resource_id))
    const response = await fetch(url.toString(), { method: 'DELETE', headers })
    if (!response.ok) throw new Error('解除關聯失敗')
    return response.json()
  },

  async getProjectLinks(projectId: string): Promise<ProjectResourceLink[]> {
    const headers = await withAuthHeader()
    const response = await fetch(`${RESOURCE_BASE}/project-links/${projectId}`, { headers })
    if (!response.ok) throw new Error('讀取專案資源失敗')
    return response.json()
  },
}
