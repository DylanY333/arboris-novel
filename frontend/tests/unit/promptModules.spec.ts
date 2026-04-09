import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { usePromptModuleStore } from '@/stores/promptModules'

const { listMock } = vi.hoisted(() => ({
  listMock: vi.fn(),
}))

vi.mock('@/api/promptModules', () => ({
  PromptModulesAPI: {
    list: listMock,
  },
}))

describe('usePromptModuleStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    listMock.mockReset()
  })

  it('fetches live prompt modules from PromptModulesAPI', async () => {
    listMock.mockResolvedValue([
      {
        id: 1,
        module_id: 'module.outline.3act',
        name: '三幕大綱',
        category: 'outline',
        prompt: '...',
      },
    ])

    const store = usePromptModuleStore()
    const modules = await store.fetchModules()

    expect(listMock).toHaveBeenCalledWith(undefined)
    expect(store.error).toBeNull()
    expect(modules).toHaveLength(1)
    expect(store.modules[0].module_id).toBe('module.outline.3act')
    expect(store.selectedModuleId).toBe('module.outline.3act')
    expect(store.selectedModule?.module_id).toBe('module.outline.3act')
  })

  it('surfaces API errors instead of silently returning placeholder data', async () => {
    listMock.mockRejectedValue(new Error('boom'))

    const store = usePromptModuleStore()
    const modules = await store.fetchModules('outline')

    expect(listMock).toHaveBeenCalledWith('outline')
    expect(modules).toEqual([])
    expect(store.error).toBe('boom')
  })
})
