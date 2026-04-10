import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { useWorldbookStore } from '@/stores/worldbook'

const mockGet = vi.hoisted(() => vi.fn())
const mockPost = vi.hoisted(() => vi.fn())
const mockPatch = vi.hoisted(() => vi.fn())
const mockDelete = vi.hoisted(() => vi.fn())

vi.mock('axios', () => ({
  default: {
    get: mockGet,
    post: mockPost,
    patch: mockPatch,
    delete: mockDelete,
  },
}))

describe('useWorldbookStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    mockGet.mockReset()
    mockPost.mockReset()
    mockPatch.mockReset()
    mockDelete.mockReset()
  })

  it('fetchEntities 會同步 activeProjectId 並更新符合 scope 的 selected entity', async () => {
    const store = useWorldbookStore()
    store.selectEntity({ id: 1, name: 'Old Name', entity_type: 'character', summary: null, tags: [] })
    store.entityContext = {
      entity: { id: 1, name: 'Old Name', entity_type: 'character', summary: null, tags: [] },
      recent_notes: [],
      related_rag_snippets: [],
    }

    mockGet.mockResolvedValueOnce({
      data: [
        { id: 1, project_id: 'proj-1', name: 'Mentor', entity_type: 'character', summary: 'updated', tags: ['role:mentor'] },
      ],
    })

    const result = await store.fetchEntities('proj-1')

    expect(mockGet).toHaveBeenCalledWith('/api/worldbook/entities', {
      params: { project_id: 'proj-1' },
    })
    expect(store.activeProjectId).toBe('proj-1')
    expect(result).toHaveLength(1)
    expect(store.selectedEntity?.name).toBe('Mentor')
    expect(store.entityContext?.entity?.name).toBe('Mentor')
  })

  it('scope 切換抓取失敗時會清空舊 scope rows 以避免 stale-scope truth breach', async () => {
    const store = useWorldbookStore()
    store.activeProjectId = 'proj-old'
    store.entities = [
      { id: 9, project_id: 'proj-old', name: 'Legacy', entity_type: 'faction', summary: 'stale', tags: ['old'] },
    ]
    store.selectEntity({ id: 9, project_id: 'proj-old', name: 'Legacy', entity_type: 'faction', summary: 'stale', tags: ['old'] })
    store.entityContext = {
      entity: { id: 9, project_id: 'proj-old', name: 'Legacy', entity_type: 'faction', summary: 'stale', tags: ['old'] },
      recent_notes: ['stale-note'],
      related_rag_snippets: ['stale-snippet'],
    }

    mockGet.mockRejectedValueOnce(new Error('503'))

    const result = await store.fetchEntities('proj-new')

    expect(result).toEqual([])
    expect(store.activeProjectId).toBe('proj-new')
    expect(store.entities).toEqual([])
    expect(store.selectedEntity).toBeNull()
    expect(store.entityContext).toBeNull()
    expect(store.error).toBe('503')
  })

  it('createEntity 會帶入 activeProjectId 並選取新條目', async () => {
    const store = useWorldbookStore()
    store.activeProjectId = 'proj-1'

    mockPost.mockResolvedValueOnce({
      data: {
        id: 2,
        project_id: 'proj-1',
        name: 'Atlas',
        entity_type: 'world',
        summary: 'Sky realm',
        tags: ['locale:sky'],
      },
    })
    mockGet.mockResolvedValueOnce({
      data: {
        entity: {
          id: 2,
          project_id: 'proj-1',
          name: 'Atlas',
          entity_type: 'world',
          summary: 'Sky realm',
          tags: ['locale:sky'],
        },
        recent_notes: [],
        related_rag_snippets: [],
      },
    })

    const created = await store.createEntity({
      name: 'Atlas',
      entity_type: 'world',
      summary: 'Sky realm',
      tags: ['locale:sky'],
    })

    expect(mockPost).toHaveBeenCalledWith('/api/worldbook/entities', {
      name: 'Atlas',
      entity_type: 'world',
      summary: 'Sky realm',
      tags: ['locale:sky'],
      project_id: 'proj-1',
    })
    expect(created?.id).toBe(2)
    expect(store.selectedEntity?.id).toBe(2)
    expect(store.entityContext?.entity?.id).toBe(2)
    expect(store.mutationSuccess).toBe('已新增世界書條目')
  })

  it('updateEntity 會同步 list、selectedEntity 與 context entity', async () => {
    const store = useWorldbookStore()
    store.entities = [
      { id: 1, project_id: 'proj-1', name: 'Mentor', entity_type: 'character', summary: 'old', tags: ['role:mentor'] },
    ]
    store.selectEntity({ id: 1, project_id: 'proj-1', name: 'Mentor', entity_type: 'character', summary: 'old', tags: ['role:mentor'] })
    store.entityContext = {
      entity: { id: 1, project_id: 'proj-1', name: 'Mentor', entity_type: 'character', summary: 'old', tags: ['role:mentor'] },
      recent_notes: ['before'],
      related_rag_snippets: [],
    }

    mockPatch.mockResolvedValueOnce({
      data: {
        id: 1,
        project_id: 'proj-1',
        name: 'Rebels',
        entity_type: 'faction',
        summary: 'updated',
        tags: ['faction:rebels'],
      },
    })
    mockGet.mockResolvedValueOnce({
      data: {
        entity: {
          id: 1,
          project_id: 'proj-1',
          name: 'Rebels',
          entity_type: 'faction',
          summary: 'updated',
          tags: ['faction:rebels'],
        },
        recent_notes: ['after'],
        related_rag_snippets: ['snippet'],
      },
    })

    const updated = await store.updateEntity(1, {
      name: 'Rebels',
      entity_type: 'faction',
      summary: 'updated',
      tags: ['faction:rebels'],
    })

    expect(updated?.entity_type).toBe('faction')
    expect(store.entities[0].name).toBe('Rebels')
    expect(store.selectedEntity?.entity_type).toBe('faction')
    expect(store.entityContext?.entity?.name).toBe('Rebels')
    expect(store.entityContext?.recent_notes).toEqual(['after'])
    expect(store.entityContext?.related_rag_snippets).toEqual(['snippet'])
  })

  it('deleteEntity 刪除已選取條目時會清空 selection/context', async () => {
    const store = useWorldbookStore()
    store.entities = [
      { id: 1, project_id: 'proj-1', name: 'Mentor', entity_type: 'character', summary: null, tags: ['role:mentor'] },
      { id: 2, project_id: 'proj-1', name: 'Harbor', entity_type: 'location', summary: null, tags: ['locale:coastal'] },
    ]
    store.selectEntity({ id: 1, project_id: 'proj-1', name: 'Mentor', entity_type: 'character', summary: null, tags: ['role:mentor'] })
    store.entityContext = {
      entity: { id: 1, project_id: 'proj-1', name: 'Mentor', entity_type: 'character', summary: null, tags: ['role:mentor'] },
      recent_notes: [],
      related_rag_snippets: [],
    }

    mockDelete.mockResolvedValueOnce({ data: { ok: true } })

    const ok = await store.deleteEntity(1)

    expect(ok).toBe(true)
    expect(store.entities).toHaveLength(1)
    expect(store.entities[0].id).toBe(2)
    expect(store.selectedEntity).toBeNull()
    expect(store.entityContext).toBeNull()
    expect(store.mutationSuccess).toBe('已刪除世界書條目')
  })
})
