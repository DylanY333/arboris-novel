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

describe('ChapterLabCore prompt-control entry', () => {
  beforeEach(() => {
    push.mockReset()
    vi.mocked(WritingDeskSnapshotsAPI.getIndex).mockReset()
  })

  it('keeps the shell renderable and links into prompt controls', async () => {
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

    const promptControlButton = wrapper.findAll('button').find(button => button.text().includes('Prompt Controls'))
    expect(promptControlButton).toBeDefined()
    await promptControlButton!.trigger('click')
    expect(push).toHaveBeenCalledWith('/chapter-lab/prompt-control')
  })
})
