import axios from 'axios'
import { defineStore } from 'pinia'
import { ref } from 'vue'

export interface CharacterProfile {
  id?: string
  project_id?: string | null
  novel_id?: string | null
  name?: string
  identity_core?: Record<string, unknown> | null
  psychology?: Record<string, unknown> | null
  voice?: Record<string, unknown> | null
  citaf?: Record<string, unknown> | null
  tags?: string[] | null
  created_at?: string
  updated_at?: string
}

export interface CharacterProfileList {
  items: CharacterProfile[]
  total: number
}

export interface CharacterContext {
  character_id: string
  context_text: string
  sections?: Record<string, string> | null
}

const extractErrorMessage = (err: unknown, fallback: string) => {
  const anyErr = err as { response?: { data?: { detail?: string } }; message?: string }
  return anyErr?.response?.data?.detail || anyErr?.message || fallback
}

export const useCharacterProfilesStore = defineStore('characterProfiles', () => {
  const profiles = ref<CharacterProfile[]>([])
  const total = ref(0)
  const currentProfile = ref<CharacterProfile | null>(null)
  const loadingList = ref(false)
  const loadingOne = ref(false)
  const saving = ref(false)
  const deleting = ref(false)
  const error = ref<string | null>(null)
  const lastContext = ref<CharacterContext | null>(null)
  const loadingContext = ref(false)
  const contextError = ref<string | null>(null)

  const fetchProfiles = async (params?: { projectId?: string; novelId?: string }) => {
    loadingList.value = true
    error.value = null
    try {
      const res = await axios.get('/api/characters', {
        params: {
          project_id: params?.projectId,
          novel_id: params?.novelId,
        },
      })
      const data = res.data as CharacterProfileList | CharacterProfile[]
      if (Array.isArray(data)) {
        profiles.value = data
        total.value = data.length
      } else {
        profiles.value = data.items || []
        total.value = data.total ?? data.items?.length ?? 0
      }
      return profiles.value
    } catch (err) {
      error.value = extractErrorMessage(err, '讀取角色列表失敗')
      return []
    } finally {
      loadingList.value = false
    }
  }

  const fetchProfileById = async (id: string) => {
    if (!id) return null
    loadingOne.value = true
    error.value = null
    try {
      const res = await axios.get(`/api/characters/${encodeURIComponent(id)}`)
      currentProfile.value = res.data as CharacterProfile
      return currentProfile.value
    } catch (err) {
      error.value = extractErrorMessage(err, '讀取角色詳情失敗')
      return null
    } finally {
      loadingOne.value = false
    }
  }

  const createProfile = async (payload: Partial<CharacterProfile>) => {
    saving.value = true
    error.value = null
    try {
      const res = await axios.post('/api/characters', payload)
      const created = res.data as CharacterProfile
      currentProfile.value = created
      profiles.value = [created, ...profiles.value.filter(item => item.id !== created.id)]
      total.value = Math.max(total.value, profiles.value.length)
      return created
    } catch (err) {
      error.value = extractErrorMessage(err, '新增角色失敗')
      return null
    } finally {
      saving.value = false
    }
  }

  const updateProfile = async (id: string, payload: Partial<CharacterProfile>) => {
    if (!id) return null
    saving.value = true
    error.value = null
    try {
      const res = await axios.put(`/api/characters/${encodeURIComponent(id)}`, payload)
      const updated = res.data as CharacterProfile
      currentProfile.value = updated
      profiles.value = profiles.value.map(item => (item.id === id ? updated : item))
      return updated
    } catch (err) {
      error.value = extractErrorMessage(err, '更新角色失敗')
      return null
    } finally {
      saving.value = false
    }
  }

  const deleteProfile = async (id: string) => {
    if (!id) return false
    deleting.value = true
    error.value = null
    try {
      await axios.delete(`/api/characters/${encodeURIComponent(id)}`)
      profiles.value = profiles.value.filter(item => item.id !== id)
      if (currentProfile.value?.id === id) {
        currentProfile.value = null
      }
      total.value = Math.max(0, total.value - 1, profiles.value.length)
      return true
    } catch (err) {
      error.value = extractErrorMessage(err, '刪除角色失敗')
      return false
    } finally {
      deleting.value = false
    }
  }

  const fetchCharacterContext = async (id: string) => {
    if (!id) return null
    loadingContext.value = true
    contextError.value = null
    try {
      const res = await axios.get(`/api/characters/${encodeURIComponent(id)}/context`)
      lastContext.value = res.data as CharacterContext
      return lastContext.value
    } catch (err) {
      lastContext.value = null
      contextError.value = extractErrorMessage(err, '讀取角色上下文失敗')
      return null
    } finally {
      loadingContext.value = false
    }
  }

  return {
    profiles,
    total,
    currentProfile,
    loadingList,
    loadingOne,
    saving,
    deleting,
    error,
    lastContext,
    loadingContext,
    contextError,
    fetchProfiles,
    fetchProfileById,
    createProfile,
    updateProfile,
    deleteProfile,
    fetchCharacterContext,
  }
})
