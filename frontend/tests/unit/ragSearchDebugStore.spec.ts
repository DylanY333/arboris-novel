import { beforeEach, describe, expect, it, vi } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { useRagSearchDebugStore } from '@/stores/ragSearchDebugStore'

const mockSearchRagDebug = vi.hoisted(() => vi.fn())

vi.mock('@/api/rag', async () => {
  const actual = await vi.importActual<any>('@/api/rag')
  return {
    ...actual,
    searchRagDebug: mockSearchRagDebug,
  }
})

describe('useRagSearchDebugStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    mockSearchRagDebug.mockReset()
  })

  it('runDebugSearch 對空查詢直接回報錯誤且清空 hits', async () => {
    const store = useRagSearchDebugStore()
    const result = await store.runDebugSearch({ query: '  ' })

    expect(result).toEqual([])
    expect(store.error).toBe('請輸入查詢文字')
    expect(store.hits).toEqual([])
    expect(store.selectedHit).toBeNull()
    expect(mockSearchRagDebug).not.toHaveBeenCalled()
  })

  it('成功查詢時會保存 hits、debugInfo 並選取首筆', async () => {
    mockSearchRagDebug.mockResolvedValue({
      hits: [
        { doc_id: 'd1', content: 'test', hybrid_score: 0.8, vector_score: 0.7, keyword_score: 0.6 },
      ],
      debug: { backend: 'sqlite', hit_count: 1 },
    })
    const store = useRagSearchDebugStore()

    await store.runDebugSearch({ query: '修仙' })

    expect(mockSearchRagDebug).toHaveBeenCalledTimes(1)
    expect(store.hits.length).toBe(1)
    expect(store.debugInfo?.backend).toBe('sqlite')
    expect(store.selectedHit?.doc_id).toBe('d1')
  })

  it('scoreSummary 會計算 max/min/avg', () => {
    const store = useRagSearchDebugStore()
    store.hits = [
      { doc_id: 'a', hybrid_score: 0.9 },
      { doc_id: 'b', vector_score: 0.5 },
      { doc_id: 'c', keyword_score: 0.1 },
    ] as any

    const summary = store.scoreSummary
    expect(summary).not.toBeNull()
    expect(summary?.max).toBeCloseTo(0.9)
    expect(summary?.min).toBeCloseTo(0.1)
    expect(summary?.avg).toBeCloseTo((0.9 + 0.5 + 0.1) / 3)
  })
})
