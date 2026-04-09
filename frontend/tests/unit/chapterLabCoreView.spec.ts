// @vitest-environment jsdom

import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import ChapterLabCoreView from '@/views/ChapterLabCoreView.vue'
import { WritingDeskSnapshotsAPI } from '@/api/writingdeskSnapshots'

const push = vi.fn()

vi.mock('vue-router', () => ({
  useRouter: () => ({
    push,
  }),
}))

vi.mock('@/views/WritingDesk.vue', () => ({
  default: {
    template: '<div data-testid="writing-desk-stub">Writing Desk Stub</div>',
  },
}))

vi.mock('@/api/writingdeskSnapshots', () => ({
  WritingDeskSnapshotsAPI: {
    getIndex: vi.fn(),
  },
}))

describe('ChapterLabCoreView', () => {
  beforeEach(() => {
    push.mockReset()
    vi.mocked(WritingDeskSnapshotsAPI.getIndex).mockReset()
  })

  it('loads snapshot index and renders the embedded shell', async () => {
    vi.mocked(WritingDeskSnapshotsAPI.getIndex).mockResolvedValue({
      version: 'v1',
      availability: 'present',
      snapshots: [
        {
          snapshot_id: 'snap-1',
          producer_task_id: 'AUTO-TASK-1',
        },
      ],
    })

    const wrapper = mount(ChapterLabCoreView)
    await flushPromises()

    expect(WritingDeskSnapshotsAPI.getIndex).toHaveBeenCalledTimes(1)
    expect(wrapper.text()).toContain('Chapter Lab Core')
    expect(wrapper.text()).toContain('snap-1')
    expect(wrapper.find('[data-testid="writing-desk-stub"]').exists()).toBe(true)
  })

  it('renders the missing-state message without failing closed', async () => {
    vi.mocked(WritingDeskSnapshotsAPI.getIndex).mockResolvedValue({
      version: 'v1',
      availability: 'missing',
      snapshots: [],
    })

    const wrapper = mount(ChapterLabCoreView)
    await flushPromises()

    expect(wrapper.text()).toContain('尚未生成 snapshot index')
  })
})
