import { defineStore } from 'pinia'
import { ref } from 'vue'
import axios from 'axios'

export interface WorldbookEntity {
  id?: number
  name: string
  entity_type: string
  summary?: string | null
  tags?: string[] | null
}

export interface WorldbookEntityContextSnippet {
  text: string
}

export interface WorldbookEntityContextProvenance {
  strategy: 'unavailable' | 'entity_linked' | 'hint_fallback' | 'no_match' | 'error'
  worldbook_filters_applied: boolean
  worldbook_hints_applied: boolean
  fallback_used: boolean
  snippet_count: number
}

export interface WorldbookEntityContext {
  entity: WorldbookEntity | null
  recent_notes: string[]
  related_rag_snippets: WorldbookEntityContextSnippet[]
  retrieval_provenance: WorldbookEntityContextProvenance | null
}

export const useWorldbookStore = defineStore('worldbook', () => {
  const entities = ref<WorldbookEntity[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)
  const selectedEntity = ref<WorldbookEntity | null>(null)
  const entityContext = ref<WorldbookEntityContext | null>(null)
  const contextLoading = ref(false)
  const contextError = ref<string | null>(null)

  async function fetchEntities(projectId?: string) {
    loading.value = true
    error.value = null
    try {
      const res = await axios.get('/api/worldbook/entities', {
        params: { project_id: projectId },
      })
      entities.value = Array.isArray(res.data) ? res.data : []
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取世界書失敗'
    } finally {
      loading.value = false
    }
    return entities.value
  }

  const selectEntity = (entity: WorldbookEntity | null) => {
    selectedEntity.value = entity
  }

  const fetchEntityContext = async (entityId?: number | string) => {
    if (!entityId) return null
    contextLoading.value = true
    contextError.value = null
    try {
      const res = await axios.get(`/api/worldbook/entities/${entityId}/context`)
      entityContext.value = {
        entity: res.data?.entity ?? null,
        recent_notes: res.data?.recent_notes ?? [],
        related_rag_snippets: res.data?.related_rag_snippets ?? [],
        retrieval_provenance: res.data?.retrieval_provenance ?? null,
      }
      return entityContext.value
    } catch (err) {
      contextError.value = err instanceof Error ? err.message : '讀取世界書詳情失敗'
      return null
    } finally {
      contextLoading.value = false
    }
  }

  return {
    entities,
    loading,
    error,
    selectedEntity,
    entityContext,
    contextLoading,
    contextError,
    fetchEntities,
    selectEntity,
    fetchEntityContext,
  }
})
