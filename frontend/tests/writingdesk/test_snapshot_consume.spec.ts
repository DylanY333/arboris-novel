import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import SnapshotViewer from '../../components/writingdesk/SnapshotViewer.vue'
import { consumeSnapshot } from '../../services/writingdesk/snapshot_consume_api'

describe('snapshot consume api', () => {
  it('returns ok for valid snapshot', () => {
    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      sha256: 'abc',
      payload_v3: { template_context: {} },
      rendered: { snapshot: {} },
      meta: { prompt_blocks_result: { blocks: [] }, hotcore_orchestrator: 'prompt_orchestrator_hotcore_v1' },
    }

    const result = consumeSnapshot(snapshot)

    expect(result.ok).toBe(true)
    if (result.ok) {
      expect(result.snapshot.task_id).toBe('NS-PE-911-E2E-FullLoop-v1')
    }
  })

  it('returns version_mismatch for wrong task_id', () => {
    const result = consumeSnapshot({ task_id: 'OTHER', payload_v3: {}, rendered: {}, meta: {} })
    expect(result.ok).toBe(false)
    if (!result.ok) {
      expect(result.error).toBe('version_mismatch')
    }
  })
})

describe('SnapshotViewer', () => {
  it('renders snapshot content for valid snapshot', () => {
    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: { a: 1 } },
      rendered: { snapshot: { foo: 'bar' } },
      meta: { prompt_blocks_result: { blocks: [{ block_type: 'system' }] } },
    }

    const wrapper = mount(SnapshotViewer, { props: { snapshot } })

    expect(wrapper.text()).toContain('Snapshot Viewer')
    expect(wrapper.text()).toContain('Prompt Blocks')
  })

  it('renders error for missing snapshot', () => {
    const wrapper = mount(SnapshotViewer, { props: { snapshot: {} } })

    expect(wrapper.text()).toContain('Error: missing_snapshot')
  })
})
