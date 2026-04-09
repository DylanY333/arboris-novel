// @vitest-environment jsdom

import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import RevenueHookEngineView from '@/views/RevenueHookEngineView.vue'
import { WritingDeskSnapshotsAPI } from '@/api/writingdeskSnapshots'

const push = vi.fn()

vi.mock('vue-router', () => ({
  useRouter: () => ({
    push,
  }),
}))

vi.mock('@/api/writingdeskSnapshots', () => ({
  WritingDeskSnapshotsAPI: {
    getIndex: vi.fn(),
  },
}))

describe('RevenueHookEngineView', () => {
  beforeEach(() => {
    push.mockReset()
    vi.mocked(WritingDeskSnapshotsAPI.getIndex).mockReset()
  })

  it('renders read-only policy presets and links into prompt controls', async () => {
    vi.mocked(WritingDeskSnapshotsAPI.getIndex).mockResolvedValue({
      version: 'v1',
      availability: 'present',
      snapshots: [
        {
          snapshot_id: 'snap-1',
          producer_task_id: 'AUTO-MACA-NS-P11-CHAPTER-LAB-CORE-001',
        },
      ],
    })

    const wrapper = mount(RevenueHookEngineView)
    await flushPromises()

    expect(wrapper.text()).toContain('Revenue Hook Engine')
    expect(wrapper.text()).toContain('read-only')
    expect(wrapper.text()).toContain('Hook Amplify')
    expect(wrapper.text()).toContain('AUTO-MACA-NS-P11-CHAPTER-LAB-CORE-001')

    const button = wrapper.findAll('button').find(candidate => candidate.text().includes('Prompt Controls'))
    expect(button).toBeDefined()

    await button!.trigger('click')

    expect(push).toHaveBeenCalledWith('/chapter-lab/prompt-control')
  })
})
