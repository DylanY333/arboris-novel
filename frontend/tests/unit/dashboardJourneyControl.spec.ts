import { RouterLinkStub, mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'

import MainDashboardView from '@/views/MainDashboardView.vue'

describe('MainDashboardView journey control', () => {
  it('renders five primary entries and four governance entries', () => {
    const wrapper = mount(MainDashboardView, {
      global: {
        stubs: {
          RouterLink: RouterLinkStub,
        },
      },
    })

    expect(wrapper.text()).toContain('主控制台')
    expect(wrapper.text()).toContain('靈感模式')
    expect(wrapper.text()).toContain('四層大綱')
    expect(wrapper.text()).toContain('Prompt Studio')
    expect(wrapper.text()).toContain('世界書融合')
    expect(wrapper.text()).toContain('長篇工作區')
    expect(wrapper.text()).toContain('治理 / 管理 / 除錯入口')

    expect(wrapper.findAll('[data-testid^="primary-entry-"]')).toHaveLength(5)
    expect(wrapper.findAll('[data-testid^="secondary-entry-"]')).toHaveLength(4)
  })

  it('binds the expected route names to every entry', () => {
    const wrapper = mount(MainDashboardView, {
      global: {
        stubs: {
          RouterLink: RouterLinkStub,
        },
      },
    })

    const routes = wrapper.findAllComponents(RouterLinkStub).map(link => String(link.props('to')?.name))
    expect(routes).toEqual([
      'InspirationCapture',
      'StoryEngine',
      'PromptLibrary',
      'WorldbookManager',
      'WritingDesk',
      'Admin',
      'RAGDebug',
      'StoryContextInspector',
      'TokenDashboard',
    ])
  })
})
