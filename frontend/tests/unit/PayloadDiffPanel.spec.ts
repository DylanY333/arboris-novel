import { beforeEach, describe, expect, it } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { nextTick } from 'vue'
import PayloadDiffPanel from '@/components/inspector/PayloadDiffPanel.vue'
import { useStoryPayloadDiffStore } from '@/stores/storyPayloadDiffStore'
import { useStoryContextInspectorStore } from '@/stores/storyContextInspectorStore'

const mountWithPinia = () => {
  const pinia = createPinia()
  setActivePinia(pinia)
  const inspectorStore = useStoryContextInspectorStore()
  const diffStore = useStoryPayloadDiffStore()
  const wrapper = mount(PayloadDiffPanel, {
    global: { plugins: [pinia] },
  })
  return { wrapper, inspectorStore, diffStore }
}

describe('PayloadDiffPanel.vue', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('基礎畫面載入', () => {
    const { wrapper } = mountWithPinia()
    const textareas = wrapper.findAll('textarea')
    expect(textareas).toHaveLength(2)
    expect(wrapper.text()).toContain('請先輸入或帶入 JSON')
  })

  it('手動輸入 JSON 會產生 diff 並高亮差異', async () => {
    const { wrapper } = mountWithPinia()
    const [left, right] = wrapper.findAll('textarea')
    await left.setValue('{"a":1,"b":2}')
    await right.setValue('{"a":1,"b":3}')
    await nextTick()

    const highlights = wrapper.findAll('.bg-yellow-50')
    expect(highlights.length).toBeGreaterThan(0)
    expect(wrapper.findAll('pre').length).toBeGreaterThan(0)
  })

  it('可從 inspector 一鍵填入左側並 prettify JSON', async () => {
    const { wrapper, inspectorStore, diffStore } = mountWithPinia()
    inspectorStore.data = { payload_v2: { foo: 'bar' } } as any
    await nextTick()

    const button = wrapper.findAll('button').find((btn) => btn.text() === '從 Inspector 填入左側')
    expect(button).toBeDefined()
    await button!.trigger('click')
    await nextTick()

    expect(diffStore.leftSource).toBe('inspector')
    expect(diffStore.leftRaw).toContain('"foo": "bar"')
    const leftTextarea = wrapper.findAll('textarea')[0]
    expect((leftTextarea.element as HTMLTextAreaElement).value).toContain('"foo": "bar"')
  })

  it('清空按鈕會重置該側 raw 並更新 hasDiff', async () => {
    const pinia = createPinia()
    setActivePinia(pinia)
    const diffStore = useStoryPayloadDiffStore()
    diffStore.setLeftRaw('{"a":1}')
    diffStore.setRightRaw('{"a":1}')
    const wrapper = mount(PayloadDiffPanel, { global: { plugins: [pinia] } })

    const button = wrapper.findAll('button').find((btn) => btn.text() === '清空左側')
    expect(button).toBeDefined()
    await button!.trigger('click')
    await nextTick()

    expect(diffStore.leftRaw).toBe('')
    expect(diffStore.hasDiff).toBe(true)
  })
})
