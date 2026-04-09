import { mount } from '@vue/test-utils'
import { createRouter, createWebHistory } from 'vue-router'

import FeedbackLoopIntegrationView from '@/views/FeedbackLoopIntegrationView.vue'

describe('FeedbackLoopIntegrationView', () => {
  it('renders bounded writeback copy and terminal boundary', () => {
    const wrapper = mount(FeedbackLoopIntegrationView)

    expect(wrapper.text()).toContain('Feedback Loop Integration')
    expect(wrapper.text()).toContain('Bounded writeback targets')
    expect(wrapper.text()).toContain('No new subsystem')
    expect(wrapper.text()).toContain('WritingDesk handoff')
    expect(wrapper.text()).toContain('Prompt / template signal')
  })

  it('routes into WritingDesk from the action bar', async () => {
    const push = vi.fn()
    const router = createRouter({
      history: createWebHistory(),
      routes: [],
    })
    router.push = push as never

    const wrapper = mount(FeedbackLoopIntegrationView, {
      global: {
        plugins: [router],
      },
    })

    const button = wrapper.findAll('button').find(candidate => candidate.text().includes('WritingDesk'))
    expect(button).toBeDefined()

    await button!.trigger('click')

    expect(push).toHaveBeenCalledWith('/writing-desk')
  })
})
