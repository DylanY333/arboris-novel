import { mount } from '@vue/test-utils'
import { createRouter, createWebHistory } from 'vue-router'

import RankingSelectionEngineView from '@/views/RankingSelectionEngineView.vue'

describe('RankingSelectionEngine feedback entry', () => {
  it('routes into feedback loop integration from ranking selection', async () => {
    const push = vi.fn()
    const router = createRouter({
      history: createWebHistory(),
      routes: [],
    })
    router.push = push as never

    const wrapper = mount(RankingSelectionEngineView, {
      global: {
        plugins: [router],
      },
    })

    const button = wrapper.findAll('button').find(candidate => candidate.text().includes('Feedback Loop'))
    expect(button).toBeDefined()

    await button!.trigger('click')

    expect(push).toHaveBeenCalledWith('/chapter-lab/feedback-loop')
  })
})
