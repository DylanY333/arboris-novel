// @vitest-environment jsdom

import { mount } from '@vue/test-utils'
import { describe, expect, it, vi } from 'vitest'

import PromptControlPanelView from '@/views/PromptControlPanelView.vue'

const push = vi.fn()

vi.mock('vue-router', () => ({
  useRouter: () => ({
    push,
  }),
}))

vi.mock('@/components/LLMSettings.vue', () => ({
  default: {
    template: '<div data-testid="llm-settings-stub">LLM Settings Stub</div>',
  },
}))

describe('PromptControlPanel experiment entry', () => {
  it('keeps prompt controls renderable and links into auto experiments', async () => {
    push.mockReset()
    const wrapper = mount(PromptControlPanelView)

    const experimentButton = wrapper.findAll('button').find(button => button.text().includes('Auto Experiments'))
    expect(experimentButton).toBeDefined()
    await experimentButton!.trigger('click')
    expect(push).toHaveBeenCalledWith('/chapter-lab/experiments')
  })
})
