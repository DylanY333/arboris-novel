import { mount } from '@vue/test-utils'
import { createRouter, createWebHistory } from 'vue-router'

import RankingSelectionEngineView from '@/views/RankingSelectionEngineView.vue'

describe('RankingSelectionEngineView', () => {
  it('renders sealed signal copy and deterministic winner', () => {
    const wrapper = mount(RankingSelectionEngineView)

    expect(wrapper.text()).toContain('Ranking & Selection Engine')
    expect(wrapper.text()).toContain('Sealed signals only')
    expect(wrapper.text()).toContain('No new scoring universe')
    expect(wrapper.text()).toContain('Selected winner')
    expect(wrapper.text()).toContain('Experiment A')
  })

  it('routes back to experiments from the action bar', async () => {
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

    const button = wrapper.findAll('button').find(candidate => candidate.text().includes('Auto Experiments'))
    expect(button).toBeDefined()

    await button!.trigger('click')

    expect(push).toHaveBeenCalledWith('/chapter-lab/experiments')
  })
})
