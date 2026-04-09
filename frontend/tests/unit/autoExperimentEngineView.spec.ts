// @vitest-environment jsdom

import { mount } from '@vue/test-utils'
import { describe, expect, it, vi } from 'vitest'

import AutoExperimentEngineView from '@/views/AutoExperimentEngineView.vue'

const push = vi.fn()

vi.mock('vue-router', () => ({
  useRouter: () => ({
    push,
  }),
}))

describe('AutoExperimentEngineView', () => {
  it('renders bounded experiment axes and preview runs', () => {
    const wrapper = mount(AutoExperimentEngineView)

    expect(wrapper.text()).toContain('Auto Experiment Engine')
    expect(wrapper.text()).toContain('Prompt variants')
    expect(wrapper.text()).toContain('Batch Jobs')
    expect(wrapper.text()).toContain('bounded preview')
  })

  it('routes back to prompt controls from the experiment shell', async () => {
    push.mockReset()
    const wrapper = mount(AutoExperimentEngineView)

    const promptControlButton = wrapper.findAll('button').find(button => button.text().includes('Prompt Controls'))
    expect(promptControlButton).toBeDefined()
    await promptControlButton!.trigger('click')
    expect(push).toHaveBeenCalledWith('/chapter-lab/prompt-control')
  })
})
