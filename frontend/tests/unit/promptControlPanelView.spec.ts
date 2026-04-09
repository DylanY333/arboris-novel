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

describe('PromptControlPanelView', () => {
  it('renders bounded prompt controls and embedded LLM settings', () => {
    const wrapper = mount(PromptControlPanelView)

    expect(wrapper.text()).toContain('Prompt Control Panel')
    expect(wrapper.text()).toContain('Outline Draft')
    expect(wrapper.text()).toContain('Worldbook / Characters')
    expect(wrapper.find('[data-testid="llm-settings-stub"]').exists()).toBe(true)
  })

  it('routes to Prompt Studio from the bounded control surface', async () => {
    push.mockReset()
    const wrapper = mount(PromptControlPanelView)

    await wrapper.get('button').trigger('click')
    expect(push).toHaveBeenCalledWith('/chapter-lab')

    const promptStudioButton = wrapper.findAll('button').find(button => button.text().includes('Prompt Studio'))
    expect(promptStudioButton).toBeDefined()
    await promptStudioButton!.trigger('click')
    expect(push).toHaveBeenCalledWith('/prompt-studio')
  })
})
