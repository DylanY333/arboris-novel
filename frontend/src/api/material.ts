import { API_BASE_URL, API_PREFIX } from './novel'

const MATERIAL_BASE = `${API_BASE_URL}${API_PREFIX}/materials`

const withAuthHeader = async () => {
  const { useAuthStore } = await import('@/stores/auth')
  const authStore = useAuthStore()
  const headers = new Headers()
  if (authStore.token) {
    headers.set('Authorization', `Bearer ${authStore.token}`)
  }
  return headers
}

export interface MaterialCategory {
  id: number
  name: string
  slug: string
  description?: string | null
  parent_id?: number | null
  sort_order: number
  created_at: string
  updated_at: string
}

export interface Material {
  id: number
  title: string
  subtitle?: string | null
  summary?: string | null
  content?: string | null
  category_id?: number | null
  source?: string | null
  source_type?: string | null
  imported_from?: string | null
  status: string
  is_public: boolean
  tags?: string[] | null
  extra_metadata?: Record<string, any> | null
  created_at: string
  updated_at: string
  user_id?: number | null
  attachments: MaterialAttachment[]
}

export interface MaterialAttachment {
  id: number
  filename: string
  file_type?: string | null
  storage_path: string
  file_size: number
  checksum?: string | null
  created_at: string
}

export interface MaterialQuery {
  limit?: number
  offset?: number
  search?: string
  category_ids?: number[]
  status?: string
}

export interface MaterialPayload {
  title: string
  subtitle?: string | null
  summary?: string | null
  content?: string | null
  category_id?: number | null
  source?: string | null
  source_type?: string | null
  imported_from?: string | null
  tags?: string[] | null
  extra_metadata?: Record<string, any> | null
  status?: string
  is_public?: boolean
}

export const materialAPI = {
  async uploadMaterial(formData: FormData): Promise<Material> {
    const headers = await withAuthHeader()
    const response = await fetch(`${MATERIAL_BASE}/upload`, {
      method: 'POST',
      headers,
      body: formData,
    })
    if (!response.ok) {
      const message = await response.text()
      throw new Error(message || '上傳素材失敗')
    }
    return response.json()
  },

  async listCategories(): Promise<MaterialCategory[]> {
    const headers = await withAuthHeader()
    const response = await fetch(`${MATERIAL_BASE}/categories`, { headers })
    if (!response.ok) {
      throw new Error('無法取得素材分類')
    }
    return response.json()
  },

  async createCategory(payload: Partial<MaterialCategory>): Promise<MaterialCategory> {
    const headers = await withAuthHeader()
    headers.set('Content-Type', 'application/json')
    const response = await fetch(`${MATERIAL_BASE}/categories`, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) {
      throw new Error('建立分類失敗')
    }
    return response.json()
  },

  async listMaterials(params: MaterialQuery = {}): Promise<Material[]> {
    const headers = await withAuthHeader()
    const searchParams = new URLSearchParams()
    if (params.limit != null) searchParams.set('limit', String(params.limit))
    if (params.offset != null) searchParams.set('offset', String(params.offset))
    if (params.search) searchParams.set('search', params.search)
    if (params.status) searchParams.set('status', params.status)
    if (params.category_ids) {
      params.category_ids.forEach((id) => searchParams.append('category_ids', String(id)))
    }
    const url = `${MATERIAL_BASE}?${searchParams.toString()}`
    const response = await fetch(url, { headers })
    if (!response.ok) {
      throw new Error('無法取得素材列表')
    }
    return response.json()
  },

  async getMaterial(id: number): Promise<Material> {
    const headers = await withAuthHeader()
    const response = await fetch(`${MATERIAL_BASE}/${id}`, { headers })
    if (!response.ok) {
      throw new Error('無法取得素材內容')
    }
    return response.json()
  },

  async createMaterial(payload: MaterialPayload): Promise<Material> {
    const headers = await withAuthHeader()
    headers.set('Content-Type', 'application/json')
    const response = await fetch(MATERIAL_BASE, {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) {
      const message = await response.text()
      throw new Error(message || '建立素材失敗')
    }
    return response.json()
  },

  async updateMaterial(id: number, payload: MaterialPayload): Promise<Material> {
    const headers = await withAuthHeader()
    headers.set('Content-Type', 'application/json')
    const response = await fetch(`${MATERIAL_BASE}/${id}`, {
      method: 'PATCH',
      headers,
      body: JSON.stringify(payload),
    })
    if (!response.ok) {
      throw new Error('更新素材失敗')
    }
    return response.json()
  },

  async deleteMaterial(id: number): Promise<void> {
    const headers = await withAuthHeader()
    const response = await fetch(`${MATERIAL_BASE}/${id}`, {
      method: 'DELETE',
      headers,
    })
    if (!response.ok) {
      throw new Error('刪除素材失敗')
    }
  },

  async publishMaterial(id: number, isPublic: boolean): Promise<Material> {
    const headers = await withAuthHeader()
    headers.set('Content-Type', 'application/json')
    const response = await fetch(`${MATERIAL_BASE}/${id}/publish`, {
      method: 'POST',
      headers,
      body: JSON.stringify({ is_public: isPublic }),
    })
    if (!response.ok) {
      throw new Error('更新發布狀態失敗')
    }
    return response.json()
  },
}
