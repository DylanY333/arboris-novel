// @vitest-environment jsdom

import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import ConversionOptimizerView from '@/views/ConversionOptimizerView.vue'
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

describe('ConversionOptimizerView', () => {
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
          producer_task_id: 'AUTO-MACA-NS-P12-PRICING-STRATEGY-ENGINE-001',
        },
      ],
    })

    const wrapper = mount(ConversionOptimizerView)
    await flushPromises()

    expect(wrapper.text()).toContain('Conversion Optimizer')
    expect(wrapper.text()).toContain('read-only')
    expect(wrapper.text()).toContain('Nudge Stack')
    expect(wrapper.text()).toContain('AUTO-MACA-NS-P12-PRICING-STRATEGY-ENGINE-001')

    const button = wrapper.findAll('button').find(candidate => candidate.text().includes('Pricing Strategy'))
    expect(button).toBeDefined()

    await button!.trigger('click')

    expect(push).toHaveBeenCalledWith('/chapter-lab/pricing-strategy')
  })
})
