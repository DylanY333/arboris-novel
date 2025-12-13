import { beforeEach, describe, expect, it, vi } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useResourceLibraryStore } from '@/stores/resourceLibrary'

vi.mock('@/api/resourceLibrary', () => ({
  resourceLibraryAPI: {
    createCharacter: vi.fn(async (payload) => ({ id: 101, user_id: 1, created_at: '', updated_at: '', ...payload })),
    createWorldSetting: vi.fn(async (payload) => ({ id: 201, user_id: 1, created_at: '', updated_at: '', ...payload })),
    getCharacters: vi.fn(async () => []),
    getWorldSettings: vi.fn(async () => []),
    linkToProject: vi.fn(async (payload) => ({ id: 1, created_at: '', ...payload })),
  },
}))

describe('resourceLibrary store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('creates character and appends to list', async () => {
    const store = useResourceLibraryStore()
    const created = await store.createCharacter({ name: 'Tester', is_public: false })
    expect(created.id).toBe(101)
    expect(store.characters[0].name).toBe('Tester')
  })

  it('links resource to project with default payload', async () => {
    const store = useResourceLibraryStore()
    const link = await store.linkResource({
      project_id: 'proj-1',
      resource_type: 'character',
      resource_id: 10,
      link_mode: 'reference',
    })
    expect(link.project_id).toBe('proj-1')
    expect(store.projectLinks['proj-1']).toHaveLength(1)
  })
})
