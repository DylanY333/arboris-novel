import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import axios from 'axios'
import { useWorldbookStore } from '@/stores/worldbook'

vi.mock('axios')

const mockedAxios = vi.mocked(axios, true)

describe('useWorldbookStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    mockedAxios.get.mockReset()
  })

  it('maps typed entity context and retrieval provenance from the API response', async () => {
    mockedAxios.get.mockResolvedValue({
      data: {
        entity: {
          id: 7,
          name: '阮霧燈',
          entity_type: 'character',
          summary: '先拆穿貪心再談交易的人',
          tags: ['主角', '審訊'],
        },
        recent_notes: ['她從不把沉默當成安全。'],
        related_rag_snippets: [{ text: '她先盯著撒謊的人。' }],
        retrieval_provenance: {
          strategy: 'hint_fallback',
          worldbook_filters_applied: true,
          worldbook_hints_applied: true,
          fallback_used: true,
          snippet_count: 1,
        },
      },
    })

    const store = useWorldbookStore()
    const context = await store.fetchEntityContext(7)

    expect(mockedAxios.get).toHaveBeenCalledWith('/api/worldbook/entities/7/context')
    expect(context?.entity?.name).toBe('阮霧燈')
    expect(context?.recent_notes).toEqual(['她從不把沉默當成安全。'])
    expect(context?.related_rag_snippets).toEqual([{ text: '她先盯著撒謊的人。' }])
    expect(context?.retrieval_provenance?.strategy).toBe('hint_fallback')
    expect(context?.retrieval_provenance?.fallback_used).toBe(true)
  })

  it('surfaces context fetch failures instead of returning stale provenance', async () => {
    mockedAxios.get.mockRejectedValue(new Error('context boom'))

    const store = useWorldbookStore()
    const context = await store.fetchEntityContext(8)

    expect(context).toBeNull()
    expect(store.contextError).toBe('context boom')
    expect(store.entityContext).toBeNull()
  })
})
