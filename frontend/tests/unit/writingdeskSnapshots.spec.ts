import { beforeEach, describe, expect, it, vi } from 'vitest'
import axios from 'axios'

import { WritingDeskSnapshotsAPI } from '@/api/writingdeskSnapshots'

vi.mock('axios')

const mockedAxios = vi.mocked(axios, true)

describe('WritingDeskSnapshotsAPI', () => {
  beforeEach(() => {
    mockedAxios.get.mockReset()
    mockedAxios.isAxiosError.mockReset()
  })

  it('maps snapshot index success into a typed present payload', async () => {
    mockedAxios.get.mockResolvedValue({
      data: {
        version: 'v1',
        snapshots: [
          {
            snapshot_id: 'snap-1',
            producer_task_id: 'TASK-1',
            created_at: '2026-03-15T12:00:00Z',
          },
        ],
      },
    })

    const index = await WritingDeskSnapshotsAPI.getIndex()

    expect(mockedAxios.get).toHaveBeenCalledWith('/api/writingdesk/snapshots/index')
    expect(index.availability).toBe('present')
    expect(index.snapshots).toHaveLength(1)
    expect(index.snapshots[0].snapshot_id).toBe('snap-1')
  })

  it('treats snapshot_index_missing as an empty but valid frontend state', async () => {
    mockedAxios.get.mockRejectedValue({
      response: {
        status: 404,
        data: {
          detail: 'snapshot_index_missing',
        },
      },
    })
    mockedAxios.isAxiosError.mockReturnValue(true)

    const index = await WritingDeskSnapshotsAPI.getIndex()

    expect(index.availability).toBe('missing')
    expect(index.snapshots).toEqual([])
  })

  it('forwards getSnapshot to the backend snapshot endpoint', async () => {
    mockedAxios.get.mockResolvedValue({
      data: {
        snapshot_id: 'snap-2',
        rendered: {
          final_prompt: 'hello',
        },
      },
    })

    const snapshot = await WritingDeskSnapshotsAPI.getSnapshot('snap-2')

    expect(mockedAxios.get).toHaveBeenCalledWith('/api/writingdesk/snapshots/snap-2')
    expect(snapshot).toEqual({
      snapshot_id: 'snap-2',
      rendered: {
        final_prompt: 'hello',
      },
    })
  })
})
