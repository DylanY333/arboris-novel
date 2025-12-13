import { defineStore } from 'pinia'
import { ref } from 'vue'
import {
  createCharacter as createCharacterApi,
  deleteCharacter as deleteCharacterApi,
  fetchCharacter as fetchCharacterApi,
  fetchCharacters as fetchCharactersApi,
  updateCharacter as updateCharacterApi,
} from '@/api/character'
import type {
  CITAFItem,
  CITAFv2,
  CharacterProfile,
  CreateCharacterPayload,
  UpdateCharacterPayload,
} from '@/api/character'

type CitafDimension = 'contradictions' | 'instincts' | 'triggers' | 'aspirations' | 'fears'

const safeList = <T>(value?: T[] | null): T[] => (Array.isArray(value) ? [...value] : [])

const normalizeCitaf = (citaf?: CITAFv2 | null): CITAFv2 => ({
  contradictions: safeList(citaf?.contradictions),
  instincts: safeList(citaf?.instincts),
  triggers: safeList(citaf?.triggers),
  aspirations: safeList(citaf?.aspirations),
  fears: safeList(citaf?.fears),
  summary: citaf?.summary,
})

const normalizeProfile = (profile: CharacterProfile): CharacterProfile => ({
  ...profile,
  citaf: normalizeCitaf(profile.citaf),
})

export const useCharacterStore = defineStore('character', () => {
  const characters = ref<CharacterProfile[]>([])
  const currentCharacter = ref<CharacterProfile | null>(null)
  const isLoading = ref(false)
  const error = ref<string | null>(null)

  const syncCurrentInList = () => {
    if (!currentCharacter.value) return
    characters.value = characters.value.map(item =>
      item.id === currentCharacter.value?.id ? currentCharacter.value! : item,
    )
  }

  const loadCharacters = async (params?: { projectId?: string; novelId?: string }) => {
    isLoading.value = true
    error.value = null
    try {
      const data = await fetchCharactersApi(params)
      characters.value = data.map(normalizeProfile)
    } catch (err) {
      error.value = err instanceof Error ? err.message : '載入角色列表失敗'
    } finally {
      isLoading.value = false
    }
  }

  const loadCharacter = async (id: string) => {
    if (!id) return null
    isLoading.value = true
    error.value = null
    try {
      const data = await fetchCharacterApi(id)
      const normalized = normalizeProfile(data)
      currentCharacter.value = normalized
      syncCurrentInList()
      return normalized
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取角色詳情失敗'
      return null
    } finally {
      isLoading.value = false
    }
  }

  const createCharacter = async (
    payload: Omit<CharacterProfile, 'id' | 'created_at' | 'updated_at'>,
  ): Promise<CharacterProfile | null> => {
    isLoading.value = true
    error.value = null
    const normalizedPayload: CreateCharacterPayload = {
      ...payload,
      citaf: normalizeCitaf(payload.citaf),
    }
    try {
      const created = await createCharacterApi(normalizedPayload)
      const normalized = normalizeProfile(created)
      characters.value = [normalized, ...characters.value]
      currentCharacter.value = normalized
      return normalized
    } catch (err) {
      error.value = err instanceof Error ? err.message : '建立角色失敗'
      return null
    } finally {
      isLoading.value = false
    }
  }

  const updateCharacter = async (
    id: string,
    payload: Partial<CharacterProfile>,
  ): Promise<CharacterProfile | null> => {
    if (!id) return null
    isLoading.value = true
    error.value = null
    const normalizedPayload: UpdateCharacterPayload = {
      ...payload,
      citaf: payload.citaf ? normalizeCitaf(payload.citaf) : undefined,
    }
    try {
      const updated = await updateCharacterApi(id, normalizedPayload)
      const normalized = normalizeProfile(updated)
      characters.value = characters.value.map(item => (item.id === id ? normalized : item))
      currentCharacter.value = normalized
      return normalized
    } catch (err) {
      error.value = err instanceof Error ? err.message : '更新角色失敗'
      return null
    } finally {
      isLoading.value = false
    }
  }

  const deleteCharacter = async (id: string) => {
    if (!id) return false
    isLoading.value = true
    error.value = null
    try {
      await deleteCharacterApi(id)
      characters.value = characters.value.filter(item => item.id !== id)
      if (currentCharacter.value?.id === id) {
        currentCharacter.value = null
      }
      return true
    } catch (err) {
      error.value = err instanceof Error ? err.message : '刪除角色失敗'
      return false
    } finally {
      isLoading.value = false
    }
  }

  const addCITAFItem = (dimension: CitafDimension, item: CITAFItem) => {
    if (!currentCharacter.value) return
    const citaf = normalizeCitaf(currentCharacter.value.citaf)
    const nextList = [...citaf[dimension], item]
    currentCharacter.value = {
      ...currentCharacter.value,
      citaf: {
        ...citaf,
        [dimension]: nextList,
      },
    }
    syncCurrentInList()
  }

  const updateCITAFItem = (dimension: CitafDimension, index: number, patch: Partial<CITAFItem>) => {
    if (!currentCharacter.value) return
    const citaf = normalizeCitaf(currentCharacter.value.citaf)
    const list = [...citaf[dimension]]
    if (!list[index]) return
    list[index] = { ...list[index], ...patch }
    list[index].examples = list[index].examples ?? []
    currentCharacter.value = {
      ...currentCharacter.value,
      citaf: {
        ...citaf,
        [dimension]: list,
      },
    }
    syncCurrentInList()
  }

  const removeCITAFItem = (dimension: CitafDimension, index: number) => {
    if (!currentCharacter.value) return
    const citaf = normalizeCitaf(currentCharacter.value.citaf)
    const list = [...citaf[dimension]]
    if (!list[index]) return
    list.splice(index, 1)
    currentCharacter.value = {
      ...currentCharacter.value,
      citaf: {
        ...citaf,
        [dimension]: list,
      },
    }
    syncCurrentInList()
  }

  return {
    characters,
    currentCharacter,
    isLoading,
    error,
    loadCharacters,
    loadCharacter,
    createCharacter,
    updateCharacter,
    deleteCharacter,
    addCITAFItem,
    updateCITAFItem,
    removeCITAFItem,
  }
})
