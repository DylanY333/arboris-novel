// @vitest-environment jsdom

import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import PricingStrategyEngineView from '@/views/PricingStrategyEngineView.vue'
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

describe('PricingStrategyEngineView', () => {
  beforeEach(() => {
    push.mockReset()
    vi.mocked(WritingDeskSnapshotsAPI.getIndex).mockReset()
  })

  it('renders read-only policy presets and links into adjacent revenue surfaces', async () => {
    vi.mocked(WritingDeskSnapshotsAPI.getIndex).mockResolvedValue({
      version: 'v1',
      availability: 'present',
      snapshots: [
        {
          snapshot_id: 'snap-1',
          producer_task_id: 'AUTO-MACA-NS-P12-RETENTION-CURVE-ENGINE-001',
        },
      ],
    })

    const wrapper = mount(PricingStrategyEngineView)
    await flushPromises()

    expect(wrapper.text()).toContain('Pricing Strategy Engine')
    expect(wrapper.text()).toContain('read-only')
    expect(wrapper.text()).toContain('Premium Ladder')
    expect(wrapper.text()).toContain('AUTO-MACA-NS-P12-RETENTION-CURVE-ENGINE-001')

    const button = wrapper.findAll('button').find(candidate => candidate.text().includes('Retention Curves'))
    expect(button).toBeDefined()

    await button!.trigger('click')

    expect(push).toHaveBeenCalledWith('/chapter-lab/retention-curves')
  })
})
