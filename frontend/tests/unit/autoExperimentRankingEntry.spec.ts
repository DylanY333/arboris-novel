import { mount } from '@vue/test-utils'
import { createRouter, createWebHistory } from 'vue-router'

import AutoExperimentEngineView from '@/views/AutoExperimentEngineView.vue'

describe('AutoExperimentEngine ranking entry', () => {
  it('routes into ranking selection from auto experiments', async () => {
    const push = vi.fn()
    const router = createRouter({
      history: createWebHistory(),
      routes: [],
    })
    router.push = push as never

    const wrapper = mount(AutoExperimentEngineView, {
      global: {
        plugins: [router],
      },
    })

    const button = wrapper.findAll('button').find(candidate => candidate.text().includes('Ranking & Selection'))
    expect(button).toBeDefined()

    await button!.trigger('click')

    expect(push).toHaveBeenCalledWith('/chapter-lab/ranking')
  })
})
