import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import {
  resourceLibraryAPI,
  type GlobalArtifact,
  type GlobalArtifactPayload,
  type GlobalCharacter,
  type GlobalCharacterPayload,
  type GlobalEvent,
  type GlobalEventPayload,
  type GlobalOrganization,
  type GlobalOrganizationPayload,
  type GlobalWorldSetting,
  type GlobalWorldSettingPayload,
  type ProjectResourceLink,
  type ResourceType,
} from '@/api/resourceLibrary'

interface ResourceFilters {
  is_public?: boolean
  tags?: string[]
  search?: string
}

export const useResourceLibraryStore = defineStore('resourceLibrary', () => {
  const characters = ref<GlobalCharacter[]>([])
  const worldSettings = ref<GlobalWorldSetting[]>([])
  const events = ref<GlobalEvent[]>([])
  const organizations = ref<GlobalOrganization[]>([])
  const artifacts = ref<GlobalArtifact[]>([])
  const projectLinks = ref<Record<string, ProjectResourceLink[]>>({})
  const filters = ref<ResourceFilters>({})
  const loading = ref(false)
  const error = ref<string | null>(null)

  const hasData = computed(
    () =>
      characters.value.length > 0 ||
      worldSettings.value.length > 0 ||
      events.value.length > 0 ||
      organizations.value.length > 0 ||
      artifacts.value.length > 0
  )

  async function fetchCharacters(options: ResourceFilters = {}) {
    loading.value = true
    error.value = null
    try {
      characters.value = await resourceLibraryAPI.getCharacters(options)
      filters.value = { ...filters.value, ...options }
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取角色失敗'
    } finally {
      loading.value = false
    }
  }

  async function fetchWorldSettings(options: ResourceFilters = {}) {
    loading.value = true
    error.value = null
    try {
      worldSettings.value = await resourceLibraryAPI.getWorldSettings(options)
      filters.value = { ...filters.value, ...options }
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取世界觀失敗'
    } finally {
      loading.value = false
    }
  }

  async function fetchEvents(options: ResourceFilters = {}) {
    loading.value = true
    error.value = null
    try {
      events.value = await resourceLibraryAPI.getEvents(options)
      filters.value = { ...filters.value, ...options }
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取事件失敗'
    } finally {
      loading.value = false
    }
  }

  async function fetchOrganizations(options: ResourceFilters = {}) {
    loading.value = true
    error.value = null
    try {
      organizations.value = await resourceLibraryAPI.getOrganizations(options)
      filters.value = { ...filters.value, ...options }
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取組織失敗'
    } finally {
      loading.value = false
    }
  }

  async function fetchArtifacts(options: ResourceFilters = {}) {
    loading.value = true
    error.value = null
    try {
      artifacts.value = await resourceLibraryAPI.getArtifacts(options)
      filters.value = { ...filters.value, ...options }
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取神器失敗'
    } finally {
      loading.value = false
    }
  }

  async function fetchAll(options: ResourceFilters = {}) {
    await Promise.all([
      fetchCharacters(options),
      fetchWorldSettings(options),
      fetchEvents(options),
      fetchOrganizations(options),
      fetchArtifacts(options),
    ])
  }

  async function createCharacter(payload: GlobalCharacterPayload) {
    const created = await resourceLibraryAPI.createCharacter(payload)
    characters.value.unshift(created)
    return created
  }

  async function updateCharacter(id: number, payload: GlobalCharacterPayload) {
    const updated = await resourceLibraryAPI.updateCharacter(id, payload)
    characters.value = characters.value.map((item) => (item.id === id ? updated : item))
    return updated
  }

  async function deleteCharacter(id: number) {
    await resourceLibraryAPI.deleteCharacter(id)
    characters.value = characters.value.filter((item) => item.id !== id)
  }

  async function createWorldSetting(payload: GlobalWorldSettingPayload) {
    const created = await resourceLibraryAPI.createWorldSetting(payload)
    worldSettings.value.unshift(created)
    return created
  }

  async function updateWorldSetting(id: number, payload: GlobalWorldSettingPayload) {
    const updated = await resourceLibraryAPI.updateWorldSetting(id, payload)
    worldSettings.value = worldSettings.value.map((item) => (item.id === id ? updated : item))
    return updated
  }

  async function deleteWorldSetting(id: number) {
    await resourceLibraryAPI.deleteWorldSetting(id)
    worldSettings.value = worldSettings.value.filter((item) => item.id !== id)
  }

  async function createEvent(payload: GlobalEventPayload) {
    const created = await resourceLibraryAPI.createEvent(payload)
    events.value.unshift(created)
    return created
  }

  async function updateEvent(id: number, payload: GlobalEventPayload) {
    const updated = await resourceLibraryAPI.updateEvent(id, payload)
    events.value = events.value.map((item) => (item.id === id ? updated : item))
    return updated
  }

  async function deleteEvent(id: number) {
    await resourceLibraryAPI.deleteEvent(id)
    events.value = events.value.filter((item) => item.id !== id)
  }

  async function createOrganization(payload: GlobalOrganizationPayload) {
    const created = await resourceLibraryAPI.createOrganization(payload)
    organizations.value.unshift(created)
    return created
  }

  async function updateOrganization(id: number, payload: GlobalOrganizationPayload) {
    const updated = await resourceLibraryAPI.updateOrganization(id, payload)
    organizations.value = organizations.value.map((item) => (item.id === id ? updated : item))
    return updated
  }

  async function deleteOrganization(id: number) {
    await resourceLibraryAPI.deleteOrganization(id)
    organizations.value = organizations.value.filter((item) => item.id !== id)
  }

  async function createArtifact(payload: GlobalArtifactPayload) {
    const created = await resourceLibraryAPI.createArtifact(payload)
    artifacts.value.unshift(created)
    return created
  }

  async function updateArtifact(id: number, payload: GlobalArtifactPayload) {
    const updated = await resourceLibraryAPI.updateArtifact(id, payload)
    artifacts.value = artifacts.value.map((item) => (item.id === id ? updated : item))
    return updated
  }

  async function deleteArtifact(id: number) {
    await resourceLibraryAPI.deleteArtifact(id)
    artifacts.value = artifacts.value.filter((item) => item.id !== id)
  }

  async function linkResource(payload: {
    project_id: string
    resource_type: ResourceType
    resource_id: number
    link_mode?: 'copy' | 'reference'
    local_data?: Record<string, any>
  }) {
    const link = await resourceLibraryAPI.linkToProject(payload)
    const list = projectLinks.value[payload.project_id] ?? []
    projectLinks.value[payload.project_id] = [link, ...list.filter((item) => item.id !== link.id)]
    return link
  }

  async function unlinkResource(params: { project_id: string; resource_type?: string; resource_id?: number }) {
    await resourceLibraryAPI.unlinkFromProject(params)
    if (projectLinks.value[params.project_id]) {
      projectLinks.value[params.project_id] = projectLinks.value[params.project_id].filter((item) => {
        if (params.resource_id !== undefined) {
          return item.resource_id !== params.resource_id
        }
        if (params.resource_type) {
          return item.resource_type !== params.resource_type
        }
        return false
      })
    }
  }

  async function fetchProjectLinks(projectId: string) {
    projectLinks.value[projectId] = await resourceLibraryAPI.getProjectLinks(projectId)
  }

  return {
    characters,
    worldSettings,
    events,
    organizations,
    artifacts,
    projectLinks,
    filters,
    loading,
    error,
    hasData,
    fetchCharacters,
    fetchWorldSettings,
    fetchEvents,
    fetchOrganizations,
    fetchArtifacts,
    fetchAll,
    createCharacter,
    updateCharacter,
    deleteCharacter,
    createWorldSetting,
    updateWorldSetting,
    deleteWorldSetting,
    createEvent,
    updateEvent,
    deleteEvent,
    createOrganization,
    updateOrganization,
    deleteOrganization,
    createArtifact,
    updateArtifact,
    deleteArtifact,
    linkResource,
    unlinkResource,
    fetchProjectLinks,
  }
})
