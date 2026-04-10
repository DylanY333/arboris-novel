import { defineStore } from "pinia"
import { ref } from "vue"
import axios from "axios"

export interface WorldbookEntity {
  id?: number
  project_id?: string | null
  name: string
  entity_type: string
  summary?: string | null
  tags?: string[] | null
}

export interface WorldbookEntityMutationPayload {
  name: string
  entity_type: string
  summary?: string | null
  tags?: string[] | null
}

export interface WorldbookEntityContext {
  entity: WorldbookEntity | null
  recent_notes: unknown[]
  related_rag_snippets: unknown[]
}

const extractErrorMessage = (err: unknown, fallback: string) => {
  const anyErr = err as { response?: { data?: { detail?: string } }; message?: string }
  return anyErr?.response?.data?.detail || anyErr?.message || fallback
}

const normalizeTags = (raw: unknown): string[] => {
  if (!Array.isArray(raw)) return []
  return Array.from(
    new Set(
      raw
        .map((tag) => (typeof tag === "string" ? tag.trim() : ""))
        .filter(Boolean),
    ),
  )
}

const normalizeEntity = (raw: unknown): WorldbookEntity => {
  const entity = (raw && typeof raw === "object" ? raw : {}) as Record<string, unknown>
  return {
    id: typeof entity.id === "number" ? entity.id : undefined,
    project_id: typeof entity.project_id === "string" ? entity.project_id : entity.project_id === null ? null : undefined,
    name: typeof entity.name === "string" ? entity.name : "",
    entity_type: typeof entity.entity_type === "string" ? entity.entity_type : "",
    summary: typeof entity.summary === "string" ? entity.summary : entity.summary === null ? null : null,
    tags: normalizeTags(entity.tags),
  }
}

const matchesEntity = (left: WorldbookEntity | null | undefined, right: WorldbookEntity | null | undefined) => {
  if (!left || !right) return false
  if (left.id != null && right.id != null) return left.id === right.id
  return left.name === right.name && left.entity_type === right.entity_type
}

const normalizeContext = (raw: unknown, fallbackEntity: WorldbookEntity | null = null): WorldbookEntityContext => {
  const payload = (raw && typeof raw === "object" ? raw : {}) as Record<string, unknown>
  const nextEntity = payload.entity ? normalizeEntity(payload.entity) : fallbackEntity
  return {
    entity: nextEntity,
    recent_notes: Array.isArray(payload.recent_notes) ? payload.recent_notes : [],
    related_rag_snippets: Array.isArray(payload.related_rag_snippets) ? payload.related_rag_snippets : [],
  }
}

export const useWorldbookStore = defineStore("worldbook", () => {
  const entities = ref<WorldbookEntity[]>([])
  const activeProjectId = ref<string | null>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)
  const saving = ref(false)
  const deletingId = ref<number | string | null>(null)
  const mutationError = ref<string | null>(null)
  const mutationSuccess = ref<string | null>(null)
  const selectedEntity = ref<WorldbookEntity | null>(null)
  const entityContext = ref<WorldbookEntityContext | null>(null)
  const contextLoading = ref(false)
  const contextError = ref<string | null>(null)

  const clearMutationFeedback = () => {
    mutationError.value = null
    mutationSuccess.value = null
  }

  const syncSelectedEntity = (entity: WorldbookEntity | null) => {
    selectedEntity.value = entity
    if (!entity) {
      entityContext.value = null
      contextError.value = null
      return
    }
    if (entityContext.value?.entity && matchesEntity(entityContext.value.entity, entity)) {
      entityContext.value = {
        ...entityContext.value,
        entity,
      }
      return
    }
    entityContext.value = null
    contextError.value = null
  }

  const upsertEntity = (entity: WorldbookEntity, options: { prepend?: boolean } = {}) => {
    const existingIndex = entities.value.findIndex((item) => matchesEntity(item, entity))
    if (existingIndex >= 0) {
      entities.value.splice(existingIndex, 1, entity)
      if (options.prepend && existingIndex > 0) {
        const [updated] = entities.value.splice(existingIndex, 1)
        entities.value.unshift(updated)
      }
      return
    }
    if (options.prepend) {
      entities.value.unshift(entity)
      return
    }
    entities.value.push(entity)
  }

  async function fetchEntities(projectId?: string | null) {
    const previousProjectId = activeProjectId.value
    const nextProjectId = projectId ?? null
    const scopeChanged = previousProjectId !== nextProjectId

    activeProjectId.value = nextProjectId
    loading.value = true
    error.value = null
    try {
      const res = await axios.get("/api/worldbook/entities", {
        params: { project_id: activeProjectId.value || undefined },
      })
      const nextEntities = Array.isArray(res.data) ? res.data.map((item) => normalizeEntity(item)) : []
      entities.value = nextEntities

      if (!nextEntities.length) {
        syncSelectedEntity(null)
        return entities.value
      }

      if (selectedEntity.value) {
        const matched = nextEntities.find((item) => matchesEntity(item, selectedEntity.value)) ?? null
        syncSelectedEntity(matched)
      }

      return entities.value
    } catch (err) {
      error.value = extractErrorMessage(err, "讀取世界書失敗")
      if (scopeChanged) {
        entities.value = []
        syncSelectedEntity(null)
      }
      return []
    } finally {
      loading.value = false
    }
  }

  const selectEntity = (entity: WorldbookEntity | null) => {
    syncSelectedEntity(entity ? normalizeEntity(entity) : null)
  }

  const fetchEntityContext = async (entityId?: number | string) => {
    if (!entityId) return null
    contextLoading.value = true
    contextError.value = null
    try {
      const res = await axios.get(`/api/worldbook/entities/${entityId}/context`)
      const fallbackEntity = selectedEntity.value && String(selectedEntity.value.id) === String(entityId)
        ? selectedEntity.value
        : null
      const nextContext = normalizeContext(res.data, fallbackEntity)
      entityContext.value = nextContext
      if (nextContext.entity && matchesEntity(selectedEntity.value, nextContext.entity)) {
        selectedEntity.value = nextContext.entity
      }
      return entityContext.value
    } catch (err) {
      entityContext.value = null
      contextError.value = extractErrorMessage(err, "讀取世界書詳情失敗")
      return null
    } finally {
      contextLoading.value = false
    }
  }

  const createEntity = async (payload: WorldbookEntityMutationPayload) => {
    saving.value = true
    clearMutationFeedback()
    try {
      const body = {
        ...payload,
        project_id: activeProjectId.value || undefined,
      }
      const res = await axios.post("/api/worldbook/entities", body)
      const created = normalizeEntity(res.data)
      upsertEntity(created, { prepend: true })
      syncSelectedEntity(created)
      entityContext.value = {
        entity: created,
        recent_notes: [],
        related_rag_snippets: [],
      }
      if (created.id != null) {
        await fetchEntityContext(created.id)
      }
      mutationSuccess.value = "已新增世界書條目"
      return created
    } catch (err) {
      mutationError.value = extractErrorMessage(err, "新增世界書條目失敗")
      return null
    } finally {
      saving.value = false
    }
  }

  const updateEntity = async (entityId: number | string, payload: WorldbookEntityMutationPayload) => {
    if (!entityId) return null
    saving.value = true
    clearMutationFeedback()
    try {
      const res = await axios.patch(`/api/worldbook/entities/${entityId}`, payload)
      const updated = normalizeEntity(res.data)
      upsertEntity(updated)
      if (matchesEntity(selectedEntity.value, updated)) {
        syncSelectedEntity(updated)
      }
      if (entityContext.value?.entity && matchesEntity(entityContext.value.entity, updated)) {
        entityContext.value = {
          ...entityContext.value,
          entity: updated,
        }
      }
      if (updated.id != null) {
        await fetchEntityContext(updated.id)
      }
      mutationSuccess.value = "已更新世界書條目"
      return updated
    } catch (err) {
      mutationError.value = extractErrorMessage(err, "更新世界書條目失敗")
      return null
    } finally {
      saving.value = false
    }
  }

  const deleteEntity = async (entityId: number | string) => {
    if (!entityId) return false
    deletingId.value = entityId
    clearMutationFeedback()
    try {
      await axios.delete(`/api/worldbook/entities/${entityId}`)
      entities.value = entities.value.filter((item) => String(item.id) !== String(entityId))
      if (selectedEntity.value && String(selectedEntity.value.id) === String(entityId)) {
        syncSelectedEntity(null)
      }
      if (entityContext.value?.entity && String(entityContext.value.entity.id) === String(entityId)) {
        entityContext.value = null
      }
      mutationSuccess.value = "已刪除世界書條目"
      return true
    } catch (err) {
      mutationError.value = extractErrorMessage(err, "刪除世界書條目失敗")
      return false
    } finally {
      deletingId.value = null
    }
  }

  return {
    entities,
    activeProjectId,
    loading,
    error,
    saving,
    deletingId,
    mutationError,
    mutationSuccess,
    selectedEntity,
    entityContext,
    contextLoading,
    contextError,
    clearMutationFeedback,
    fetchEntities,
    selectEntity,
    fetchEntityContext,
    createEntity,
    updateEntity,
    deleteEntity,
  }
})
