import axios from 'axios'

export interface WritingDeskSnapshotIndexEntry {
  snapshot_id: string
  snapshot_sha256?: string | null
  created_at?: string | null
  relative_path?: string | null
  producer_task_id?: string | null
}

export interface WritingDeskSnapshotIndex {
  version: string
  snapshots: WritingDeskSnapshotIndexEntry[]
  availability: 'present' | 'missing'
}

export const WritingDeskSnapshotsAPI = {
  async getIndex(): Promise<WritingDeskSnapshotIndex> {
    const res = await axios.get('/api/writingdesk/snapshots/index')
    const availability = res.data?.availability === 'missing' ? 'missing' : 'present'
    return {
      version: typeof res.data?.version === 'string' ? res.data.version : 'v1',
      snapshots: Array.isArray(res.data?.snapshots) ? res.data.snapshots : [],
      availability,
    }
  },

  async getSnapshot(snapshotId: string): Promise<Record<string, unknown>> {
    const res = await axios.get('/api/writingdesk/snapshots/' + snapshotId)
    return res.data
  },
}
