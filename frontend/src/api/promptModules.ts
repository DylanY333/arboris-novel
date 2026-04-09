import router from '@/router'
import { useAuthStore } from '@/stores/auth'
import { API_BASE_URL, API_PREFIX } from './novel'

const BASE_URL = `${API_BASE_URL}${API_PREFIX}/prompt-modules`

const request = async (url: string, options: RequestInit = {}) => {
  const authStore = useAuthStore()
  const headers = new Headers({
    'Content-Type': 'application/json',
    ...options.headers,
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

export interface PromptModuleRead {
  id: number
  module_id: string
  name: string
  category?: string | null
  sub_category?: string | null
  tags?: string[] | null
  inputs?: Record<string, unknown> | null
  prompt?: string | null
  style?: string | null
  examples?: Array<Record<string, unknown>> | null
  version?: string | null
  lang?: string | null
  source?: string | null
}

export const buildPromptModuleDraft = (module: PromptModuleRead): string => {
  const lines = [
    `# Prompt Module: ${module.name}`,
    `module_id=${module.module_id}`,
    `category=${module.category || 'uncategorized'}`,
    module.sub_category ? `sub_category=${module.sub_category}` : '',
    module.version ? `version=${module.version}` : '',
    module.lang ? `lang=${module.lang}` : '',
    module.tags?.length ? `tags=${module.tags.join(', ')}` : '',
    '',
    module.prompt?.trim() || '(no prompt body)',
  ].filter(Boolean)
  return lines.join('\n')
}

export const PromptModulesAPI = {
  async list(category?: string): Promise<PromptModuleRead[]> {
    const params = new URLSearchParams()
    if (category?.trim()) {
      params.set('category', category.trim())
    }
    const suffix = params.toString() ? `/?${params.toString()}` : '/'
    const data = await request(`${BASE_URL}${suffix}`)
    return Array.isArray(data) ? data : []
  },

  async get(moduleId: string): Promise<PromptModuleRead> {
    const data = await request(`${BASE_URL}/${moduleId}`)
    return data as PromptModuleRead
  },
}
