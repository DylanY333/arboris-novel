import { beforeEach, describe, expect, it, vi } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { nextTick } from 'vue'
import RAGDebugView from '@/views/RAGDebugView.vue'
import { useRagSearchDebugStore } from '@/stores/ragSearchDebugStore'

// 避免觸發真實 API。
vi.mock('@/api/rag', async () => {
  const actual = await vi.importActual<any>('@/api/rag')
  return { ...actual, searchRagDebug: vi.fn() }
})

const mountView = () => {
  const pinia = createPinia()
  setActivePinia(pinia)
  const debugStore = useRagSearchDebugStore()
  const wrapper = mount(RAGDebugView, {
    global: {
      plugins: [pinia],
    },
  })
  return { wrapper, debugStore }
}

describe('RAGDebugView - Search Debug 區塊', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('可切換至 Search Debug 分頁', async () => {
    const { wrapper } = mountView()
    const tab = wrapper.findAll('button').find((btn) => btn.text() === 'Search Debug')
    expect(tab).toBeDefined()
    await tab!.trigger('click')
    await nextTick()

    expect(wrapper.text()).toContain('Hits (Debug)')
  })

  it('點擊執行會呼叫 runDebugSearch', async () => {
    const pinia = createPinia()
    setActivePinia(pinia)
    const store = useRagSearchDebugStore()
    const runSpy = vi.spyOn(store, 'runDebugSearch').mockResolvedValue([])
    const wrapper = mount(RAGDebugView, { global: { plugins: [pinia] } })

    const debugTab = wrapper.findAll('button').find((btn) => btn.text() === 'Search Debug')
    await debugTab!.trigger('click')
    await nextTick()

    const input = wrapper.find('input[placeholder="例如：修仙 仙門 逆襲"]')
    await input.setValue('修仙 debug')
    const actionBtn = wrapper.findAll('button').find((btn) => btn.text().includes('執行 Debug Search'))
    await actionBtn!.trigger('click')

    expect(runSpy).toHaveBeenCalledTimes(1)
  })

  it('呈現 score_breakdown、matched terms 與高亮內容', async () => {
    const { wrapper, debugStore } = mountView()
    const hit = {
      doc_id: 'd1',
      chunk_index: 0,
      content: '修仙者在仙門修煉靈根',
      vector_score: 0.8,
      keyword_score: 0.7,
      hybrid_score: 0.9,
      score_breakdown: {
        alpha: 0.85,
        beta: 0.15,
        raw_vector_score: 0.8,
        raw_keyword_score: 0.7,
        vector_norm: 0.8,
        keyword_norm: 0.7,
        hybrid_score: 0.9,
      },
      matched_terms: [{ term: '修仙', positions: [0, 5] }],
      metadata: {},
    }
    debugStore.hits = [hit] as any
    debugStore.selectedHit = null

    const tab = wrapper.findAll('button').find((btn) => btn.text() === 'Search Debug')
    await tab!.trigger('click')
    await nextTick()

    const row = wrapper.find('tbody tr')
    await row.trigger('click')
    await nextTick()

    debugStore.selectedHit = hit
    await nextTick()

    const breakdownText = wrapper.text()
    expect(breakdownText).toContain('alpha')
    expect(breakdownText).toContain('beta')
    expect(breakdownText).toContain('raw_vector_score')

    expect(wrapper.html()).toContain('修仙')
    expect(wrapper.html()).toContain('<mark')
  })
})
