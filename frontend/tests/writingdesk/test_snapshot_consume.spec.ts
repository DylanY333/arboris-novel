import { flushPromises, mount } from '@vue/test-utils'
import { createHash } from 'node:crypto'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import SnapshotViewer from '../../components/writingdesk/SnapshotViewer.vue'
import {
  consumeSnapshot,
  getIndexCacheState,
  getSnapshotCacheState,
  listSnapshots,
  loadSnapshotById,
  resetSnapshotIndexCache,
} from '../../services/writingdesk/snapshot_consume_api'

const makeCanonicalSnapshot = (overrides: Record<string, any> = {}) => {
  const evaluationPreview = {
    score: 5,
    summary: 'pace stable',
    revision_suggestions: ['Tighten the opening.', 'Increase conflict clarity.'],
    evaluator_hints: ['Hook feels soft.', 'Pacing drifts in middle.'],
  }
  const base = {
    task_id: 'NS-PE-911-E2E-FullLoop-v1',
    snapshot_id: 'snap-001',
    snapshot_sha256: 'sha-001',
    sha256: 'sha-001',
    payload_v3: {
      template_context: { a: 1 },
      orchestrator_context: { chapter_id: 1 },
      evaluator_context: evaluationPreview,
    },
    rendered: {
      final_prompt: 'prompt',
      snapshot: {
        template_context: { a: 1 },
        orchestrator_context: { chapter_id: 1 },
        evaluator_context: evaluationPreview,
      },
      generation_result: { text: 'hello' },
      evaluation_preview: evaluationPreview,
      revision_suggestions: ['WRONG_SOURCE'],
      evaluator_hints: ['WRONG_HINT'],
    },
    meta: {
      prompt_blocks_result: { blocks: [] },
      hotcore_orchestrator: 'prompt_orchestrator_hotcore_v1',
      evaluation_source: 'payload_v3.evaluator_context',
      evaluation_hash: createHash('sha256')
        .update(JSON.stringify(evaluationPreview))
        .digest('hex'),
      snapshot_created_at: '2026-03-18T00:00:00Z',
    },
    next_gen_seed: {
      enabled: false,
      source: 'evaluation_preview',
      revision_ref: null,
      intent: null,
      seed_payload_ref: null,
    },
  }
  return {
    ...base,
    ...overrides,
    payload_v3: {
      ...base.payload_v3,
      ...(overrides.payload_v3 ?? {}),
    },
    rendered: {
      ...base.rendered,
      ...(overrides.rendered ?? {}),
    },
    meta: {
      ...base.meta,
      ...(overrides.meta ?? {}),
    },
  }
}

const inferSnapshotIdFromUrl = (input: RequestInfo | URL): string | null => {
  const raw = String(input)
  const marker = '/api/writingdesk/snapshots/'
  const index = raw.indexOf(marker)
  if (index === -1) {
    return null
  }
  const suffix = raw.slice(index + marker.length)
  if (!suffix || suffix === 'index') {
    return null
  }
  return decodeURIComponent(suffix)
}

const makeFetchedSnapshot = (snapshotId: string, overrides: Record<string, any> = {}) => {
  const snapshotSha256 =
    typeof overrides.snapshot_sha256 === 'string' ? overrides.snapshot_sha256 : `sha-${snapshotId}`
  return makeCanonicalSnapshot({
    snapshot_id: snapshotId,
    snapshot_sha256: snapshotSha256,
    sha256: snapshotSha256,
    ...overrides,
  })
}

const canonicalizeFetchPayload = (input: RequestInfo | URL, payload: any) => {
  if (!payload || typeof payload !== 'object' || Array.isArray(payload)) {
    return payload
  }
  if (payload.version === 'v1' && Array.isArray(payload.snapshots)) {
    return payload
  }
  if (typeof payload.task_id !== 'string') {
    return payload
  }
  const snapshotId =
    typeof payload.snapshot_id === 'string' && payload.snapshot_id.length > 0
      ? payload.snapshot_id
      : inferSnapshotIdFromUrl(input) ?? 'snap-001'
  return makeFetchedSnapshot(snapshotId, payload)
}

const mountViewer = (snapshot: Record<string, any>) =>
  mount(SnapshotViewer, { props: { snapshot: makeCanonicalSnapshot(snapshot) } })

const mockFetch = (handler: (input: RequestInfo | URL) => Promise<any>) => {
  global.fetch = vi.fn(async (input: RequestInfo | URL) => {
    const response = await handler(input)
    if (!response || typeof response !== 'object' || typeof response.json !== 'function') {
      return response
    }
    return {
      ...response,
      json: async () => canonicalizeFetchPayload(input, await response.json()),
    }
  }) as unknown as typeof fetch
}

beforeEach(() => {
  resetSnapshotIndexCache()
})

afterEach(() => {
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
})

describe('snapshot consume api', () => {
  it('returns ok for valid snapshot', () => {
    const snapshot = makeCanonicalSnapshot()

    const result = consumeSnapshot(snapshot)

    expect(result.ok).toBe(true)
    if (result.ok) {
      expect(result.snapshot.task_id).toBe('NS-PE-911-E2E-FullLoop-v1')
      expect(result.snapshot.snapshot_id).toBe('snap-001')
      expect(result.snapshot.snapshot_sha256).toBe('sha-001')
      expect(result.snapshot.rendered.evaluation_preview).toEqual({
        score: 5,
        summary: 'pace stable',
        revision_suggestions: ['Tighten the opening.', 'Increase conflict clarity.'],
        evaluator_hints: ['Hook feels soft.', 'Pacing drifts in middle.'],
      })
    }
  })

  it('returns missing_required_fields when canonical snapshot ids are missing', () => {
    const result = consumeSnapshot(
      makeCanonicalSnapshot({
        snapshot_id: undefined,
        snapshot_sha256: undefined,
      })
    )

    expect(result.ok).toBe(false)
    if (!result.ok) {
      expect(result.error).toBe('missing_required_fields')
    }
  })

  it('fails closed when evaluation source drifts from payload_v3.evaluator_context', () => {
    const result = consumeSnapshot(
      makeCanonicalSnapshot({
        rendered: { evaluation_preview: { score: 7, summary: 'drifted' } },
      }),
    )

    expect(result.ok).toBe(false)
    if (!result.ok) {
      expect(result.error).toBe('missing_required_fields')
    }
  })

  it('fails closed when next_gen_seed is enabled during P7', () => {
    const result = consumeSnapshot(
      makeCanonicalSnapshot({
        next_gen_seed: {
          enabled: true,
          source: 'evaluation_preview',
          revision_ref: null,
          intent: null,
          seed_payload_ref: null,
        },
      }),
    )

    expect(result.ok).toBe(false)
    if (!result.ok) {
      expect(result.error).toBe('missing_required_fields')
    }
  })

  it('returns version_mismatch for wrong task_id', () => {
    const result = consumeSnapshot(makeCanonicalSnapshot({ task_id: 'OTHER' }))
    expect(result.ok).toBe(false)
    if (!result.ok) {
      expect(result.error).toBe('version_mismatch')
    }
  })
})

describe('SnapshotViewer', () => {
  it('renders snapshot content for valid snapshot', () => {
    mockFetch(async () => ({
      ok: true,
      json: async () => ({ version: 'v1', snapshots: [] }),
    }))
    const snapshot = makeCanonicalSnapshot({
      meta: { ...makeCanonicalSnapshot().meta, prompt_blocks_result: { blocks: [{ block_type: 'system' }] } },
    })

    const wrapper = mountViewer(snapshot)

    expect(wrapper.text()).toContain('Snapshot Viewer')
    expect(wrapper.text()).toContain('Prompt Blocks')
    expect(wrapper.text()).toContain('Generation Result')
    expect(wrapper.text()).toContain('hello')
    expect(wrapper.text()).toContain('Evaluation Preview')
    expect(wrapper.text()).toContain('score')
    expect(wrapper.text()).toContain('Revision Suggestions')
    expect(wrapper.text()).toContain('Tighten the opening.')
    expect(wrapper.text()).toContain('Evaluator Hints')
    expect(wrapper.text()).toContain('Hook feels soft.')
  })

  it('renders error for missing snapshot', () => {
    mockFetch(async () => ({
      ok: true,
      json: async () => ({ version: 'v1', snapshots: [] }),
    }))
    const wrapper = mount(SnapshotViewer, { props: { snapshot: {} } })

    expect(wrapper.text()).toContain('Error: missing_snapshot')
  })

  it('renders N/A when rendered fields are missing', () => {
    mockFetch(async () => ({
      ok: true,
      json: async () => ({ version: 'v1', snapshots: [] }),
    }))
    const snapshot = makeCanonicalSnapshot({
      rendered: {
        generation_result: undefined,
      },
    })

    const wrapper = mountViewer(snapshot)

    expect(wrapper.text()).toContain('Error: missing_required_fields')
  })
})

describe('snapshot history list', () => {
  it('listSnapshots returns ordered entries', async () => {
    mockFetch(async () => ({
      ok: true,
      json: async () => ({
        version: 'v1',
        snapshots: [
          {
            snapshot_id: 'a',
            snapshot_sha256: 'sha-a-123456',
            created_at: '2025-01-01T00:00:00Z',
            relative_path: 'data/snapshots/a.json',
            producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
          },
          {
            snapshot_id: 'b',
            snapshot_sha256: 'sha-b-abcdef',
            created_at: '2025-01-02T00:00:00Z',
            relative_path: 'data/snapshots/b.json',
            producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
          },
        ],
      }),
    }))

    const result = await listSnapshots({ forceRefresh: true })
    expect(result[0].snapshot_id).toBe('b')
    expect(result[0].relative_path).toBe('data/snapshots/b.json')
    expect(result[0].sha8).toBe('sha-b-ab')
    expect(result[0].producer_task_id).toBe('NS-PE-911-E2E-FullLoop-v1')
    expect(result[1].snapshot_id).toBe('a')
    expect(result[1].sha8).toBe('sha-a-12')
  })

  it('renders N/A when snapshot index is missing', async () => {
    mockFetch(async () => ({
      ok: false,
      json: async () => ({}),
    }))

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: { generation_result: { text: 'ok' } },
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    expect(wrapper.text()).toContain('N/A')
    const refreshed = wrapper.get('[data-testid="index-refreshed-at"]')
    expect(refreshed.text()).toContain('N/A')
  })

  it('shows Latest badge for the newest snapshot', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'latest',
          snapshot_sha256: 'sha-latest',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/latest.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'older',
          snapshot_sha256: 'sha-older',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/older.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: {} },
          rendered: {},
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    expect(wrapper.get('[data-testid="latest-badge"]').text()).toContain('Latest')
  })

  it('fails closed when selected snapshot id and loaded snapshot id mismatch', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'expected-id',
          snapshot_sha256: 'sha-expected-id',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/expected-id.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/expected-id')) {
        return {
          ok: true,
          json: async () =>
            makeFetchedSnapshot('different-id', {
              snapshot_sha256: 'sha-different-id',
            }),
        }
      }
      return { ok: false, json: async () => ({}) }
    })

    const wrapper = mountViewer(makeCanonicalSnapshot())
    await flushPromises()

    expect(wrapper.find('.snapshot-body').exists()).toBe(true)
    expect(wrapper.text()).toContain('Error: snapshot_identity_mismatch')
    expect(wrapper.get('[data-testid="snapshot-history-select"]').element.value).toBe('expected-id')
  })

  it('hides Latest badge for non-latest snapshot', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'latest',
          snapshot_sha256: 'sha-latest',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/latest.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'older',
          snapshot_sha256: 'sha-older',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/older.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: {} },
          rendered: {},
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()

    expect(wrapper.find('[data-testid="latest-badge"]').exists()).toBe(false)
  })

  it('shows warning when viewing a non-latest snapshot', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'latest',
          snapshot_sha256: 'sha-latest',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/latest.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'older',
          snapshot_sha256: 'sha-older',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/older.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: {} },
          rendered: {},
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()

    expect(wrapper.find('[data-testid="read-latest-warning"]').exists()).toBe(true)
  })

  it('jump-to-latest clears warning without refreshing index', async () => {
    let indexFetches = 0
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'latest',
          snapshot_sha256: 'sha-latest',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/latest.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'older',
          snapshot_sha256: 'sha-older',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/older.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        indexFetches += 1
        return { ok: true, json: async () => index }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: {} },
          rendered: {},
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()
    expect(wrapper.find('[data-testid="read-latest-warning"]').exists()).toBe(true)

    await wrapper.get('[data-testid="jump-to-latest"]').trigger('click')
    await flushPromises()

    expect(wrapper.get('[data-testid="snapshot-history-select"]').element.value).toBe('latest')
    expect(wrapper.find('[data-testid="read-latest-warning"]').exists()).toBe(false)
    expect(indexFetches).toBe(1)
  })

  it('renders debug panel with read-latest keys', async () => {
    mockFetch(async () => ({
      ok: true,
      json: async () => ({ version: 'v1', snapshots: [] }),
    }))

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const panel = wrapper.get('[data-testid="read-latest-debug-panel"]')
    expect(panel.text()).toContain('selected_snapshot_id=')
    expect(panel.text()).toContain('latest_snapshot_id=')
    expect(panel.text()).toContain('is_latest=')
    expect(panel.text()).toContain('index_refreshed_at=')
    expect(panel.text()).toContain('index_cache_state=')
    expect(panel.text()).toContain('snapshot_cache_state=')
  })

  it('updates debug panel is_latest based on selection', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'latest',
          snapshot_sha256: 'sha-latest',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/latest.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'older',
          snapshot_sha256: 'sha-older',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/older.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: {} },
          rendered: {},
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const panel = wrapper.get('[data-testid="read-latest-debug-panel"]')
    expect(panel.text()).toContain('is_latest=true')

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()

    expect(panel.text()).toContain('is_latest=false')
  })

  it('shows cache state hit/miss in debug panel', async () => {
    let indexCalls = 0
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        indexCalls += 1
        if (indexCalls === 1) {
          return { ok: true, json: async () => ({ version: 'v1', snapshots: [] }) }
        }
        return {
          ok: true,
          json: async () => ({
            version: 'v1',
            snapshots: [
              {
                snapshot_id: 'latest',
                snapshot_sha256: 'sha-latest',
                created_at: '2025-01-03T00:00:00Z',
                relative_path: 'data/snapshots/latest.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
            ],
          }),
        }
      }
      if (url.endsWith('/api/writingdesk/snapshots/latest')) {
        return {
          ok: true,
          json: async () => ({
            task_id: 'NS-PE-911-E2E-FullLoop-v1',
            payload_v3: { template_context: {} },
            rendered: {},
            meta: { prompt_blocks_result: { blocks: [] } },
          }),
        }
      }
      return { ok: false, json: async () => ({}) }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const panel = wrapper.get('[data-testid="read-latest-debug-panel"]')
    expect(getIndexCacheState()).toBe('miss')
    expect(panel.text()).toContain('index_cache_state=miss')

    await (wrapper.vm as { refreshHistory: () => Promise<void> }).refreshHistory()
    await flushPromises()

    expect(getIndexCacheState()).toBe('hit')
    expect(getSnapshotCacheState('latest')).toBe('hit')
    expect(panel.text()).toContain('index_cache_state=hit')
    expect(panel.text()).toContain('snapshot_cache_state=hit')
  })

  it('shows auto-fallback hint when selected snapshot is missing', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'latest',
          snapshot_sha256: 'sha-latest',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/latest.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'missing',
          snapshot_sha256: 'sha-missing',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/missing.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/missing')) {
        return { ok: false, json: async () => ({}) }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: {} },
          rendered: { generation_result: { text: 'ok' } },
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('missing')
    await flushPromises()

    expect(wrapper.find('[data-testid="auto-fallback-hint"]').exists()).toBe(true)
  })

  it('shows auto-fallback after index refresh when selection is not latest', async () => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date('2025-02-01T10:00:00Z'))

    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'latest',
          snapshot_sha256: 'sha-latest',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/latest.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'older',
          snapshot_sha256: 'sha-older',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/older.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: { ok: true } },
          rendered: { generation_result: { text: 'ok' } },
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()

    vi.setSystemTime(new Date('2025-02-01T10:05:00Z'))
    await (wrapper.vm as { refreshHistory: () => Promise<void> }).refreshHistory()
    await flushPromises()

    expect(wrapper.find('[data-testid="auto-fallback-hint"]').exists()).toBe(true)
    const panel = wrapper.get('[data-testid="read-latest-debug-panel"]')
    expect(panel.text()).toContain('auto_fallback_suggested=true')

    vi.useRealTimers()
  })

  it('hides auto-fallback hint when latest is selected', async () => {
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return {
          ok: true,
          json: async () => ({
            version: 'v1',
            snapshots: [
              {
                snapshot_id: 'latest',
                snapshot_sha256: 'sha-latest',
                created_at: '2025-01-03T00:00:00Z',
                relative_path: 'data/snapshots/latest.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
            ],
          }),
        }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: { ok: true } },
          rendered: { generation_result: { text: 'ok' } },
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: { generation_result: { text: 'ok' } },
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    expect(wrapper.find('[data-testid="auto-fallback-hint"]').exists()).toBe(false)
  })

  it('auto-fallback button jumps to latest and hides hint', async () => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date('2025-02-02T09:00:00Z'))

    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'latest',
          snapshot_sha256: 'sha-latest',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/latest.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'older',
          snapshot_sha256: 'sha-older',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/older.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: { ok: true } },
          rendered: { generation_result: { text: 'ok' } },
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()

    vi.setSystemTime(new Date('2025-02-02T09:05:00Z'))
    await (wrapper.vm as { refreshHistory: () => Promise<void> }).refreshHistory()
    await flushPromises()

    expect(wrapper.find('[data-testid="auto-fallback-hint"]').exists()).toBe(true)

    await wrapper.get('[data-testid="auto-fallback-to-latest"]').trigger('click')
    await flushPromises()

    expect(wrapper.get('[data-testid="snapshot-history-select"]').element.value).toBe('latest')
    expect(wrapper.find('[data-testid="auto-fallback-hint"]').exists()).toBe(false)

    vi.useRealTimers()
  })

  it('does not suggest auto-fallback without refresh', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'latest',
          snapshot_sha256: 'sha-latest',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/latest.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'older',
          snapshot_sha256: 'sha-older',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/older.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: { ok: true } },
          rendered: { generation_result: { text: 'ok' } },
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()

    expect(wrapper.find('[data-testid="auto-fallback-hint"]').exists()).toBe(false)
  })

  it('auto mode off does not show suggestion', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'latest',
          snapshot_sha256: 'sha-latest',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/latest.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'older',
          snapshot_sha256: 'sha-older',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/older.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: { ok: true } },
          rendered: { generation_result: { text: 'ok' } },
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()

    expect(wrapper.find('[data-testid="auto-mode-hint"]').exists()).toBe(false)
  })

  it('auto mode suggests when index refresh changes latest', async () => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date('2025-02-03T10:00:00Z'))

    let indexCall = 0
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        indexCall += 1
        if (indexCall === 1) {
          return {
            ok: true,
            json: async () => ({
              version: 'v1',
              snapshots: [
                {
                  snapshot_id: 'latest',
                  snapshot_sha256: 'sha-latest',
                  created_at: '2025-01-03T00:00:00Z',
                  relative_path: 'data/snapshots/latest.json',
                  producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
                },
                {
                  snapshot_id: 'older',
                  snapshot_sha256: 'sha-older',
                  created_at: '2025-01-02T00:00:00Z',
                  relative_path: 'data/snapshots/older.json',
                  producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
                },
              ],
            }),
          }
        }
        return {
          ok: true,
          json: async () => ({
            version: 'v1',
            snapshots: [
              {
                snapshot_id: 'latest-new',
                snapshot_sha256: 'sha-new',
                created_at: '2025-01-04T00:00:00Z',
                relative_path: 'data/snapshots/latest-new.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
              {
                snapshot_id: 'older',
                snapshot_sha256: 'sha-older',
                created_at: '2025-01-02T00:00:00Z',
                relative_path: 'data/snapshots/older.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
            ],
          }),
        }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: { ok: true } },
          rendered: { generation_result: { text: 'ok' } },
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    await wrapper.get('[data-testid="auto-mode-enable"]').trigger('click')

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()

    vi.setSystemTime(new Date('2025-02-03T10:05:00Z'))
    await (wrapper.vm as { refreshHistory: () => Promise<void> }).refreshHistory()
    await flushPromises()

    expect(wrapper.find('[data-testid="auto-mode-hint"]').exists()).toBe(true)

    vi.useRealTimers()
  })

  it('auto mode return latest switches selection', async () => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date('2025-02-04T10:00:00Z'))

    let indexCall = 0
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        indexCall += 1
        if (indexCall === 1) {
          return {
            ok: true,
            json: async () => ({
              version: 'v1',
              snapshots: [
                {
                  snapshot_id: 'latest',
                  snapshot_sha256: 'sha-latest',
                  created_at: '2025-01-03T00:00:00Z',
                  relative_path: 'data/snapshots/latest.json',
                  producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
                },
                {
                  snapshot_id: 'older',
                  snapshot_sha256: 'sha-older',
                  created_at: '2025-01-02T00:00:00Z',
                  relative_path: 'data/snapshots/older.json',
                  producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
                },
              ],
            }),
          }
        }
        return {
          ok: true,
          json: async () => ({
            version: 'v1',
            snapshots: [
              {
                snapshot_id: 'latest-new',
                snapshot_sha256: 'sha-new',
                created_at: '2025-01-04T00:00:00Z',
                relative_path: 'data/snapshots/latest-new.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
              {
                snapshot_id: 'older',
                snapshot_sha256: 'sha-older',
                created_at: '2025-01-02T00:00:00Z',
                relative_path: 'data/snapshots/older.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
            ],
          }),
        }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: { ok: true } },
          rendered: { generation_result: { text: 'ok' } },
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    await wrapper.get('[data-testid="auto-mode-enable"]').trigger('click')

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()

    vi.setSystemTime(new Date('2025-02-04T10:05:00Z'))
    await (wrapper.vm as { refreshHistory: () => Promise<void> }).refreshHistory()
    await flushPromises()

    await wrapper.get('[data-testid="auto-mode-return-latest"]').trigger('click')
    await flushPromises()

    expect(wrapper.get('[data-testid="snapshot-history-select"]').element.value).toBe('latest-new')
    expect(wrapper.find('[data-testid="auto-mode-hint"]').exists()).toBe(false)

    vi.useRealTimers()
  })

  it('auto mode ignore hides suggestion and turns off', async () => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date('2025-02-05T10:00:00Z'))

    let indexCall = 0
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        indexCall += 1
        if (indexCall === 1) {
          return {
            ok: true,
            json: async () => ({
              version: 'v1',
              snapshots: [
                {
                  snapshot_id: 'latest',
                  snapshot_sha256: 'sha-latest',
                  created_at: '2025-01-03T00:00:00Z',
                  relative_path: 'data/snapshots/latest.json',
                  producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
                },
                {
                  snapshot_id: 'older',
                  snapshot_sha256: 'sha-older',
                  created_at: '2025-01-02T00:00:00Z',
                  relative_path: 'data/snapshots/older.json',
                  producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
                },
              ],
            }),
          }
        }
        return {
          ok: true,
          json: async () => ({
            version: 'v1',
            snapshots: [
              {
                snapshot_id: 'latest-new',
                snapshot_sha256: 'sha-new',
                created_at: '2025-01-04T00:00:00Z',
                relative_path: 'data/snapshots/latest-new.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
              {
                snapshot_id: 'older',
                snapshot_sha256: 'sha-older',
                created_at: '2025-01-02T00:00:00Z',
                relative_path: 'data/snapshots/older.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
            ],
          }),
        }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: { ok: true } },
          rendered: { generation_result: { text: 'ok' } },
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    await wrapper.get('[data-testid="auto-mode-enable"]').trigger('click')

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()

    vi.setSystemTime(new Date('2025-02-05T10:05:00Z'))
    await (wrapper.vm as { refreshHistory: () => Promise<void> }).refreshHistory()
    await flushPromises()

    expect(wrapper.find('[data-testid="auto-mode-hint"]').exists()).toBe(true)

    await wrapper.get('[data-testid="auto-mode-ignore"]').trigger('click')
    await flushPromises()

    expect(wrapper.find('[data-testid="auto-mode-hint"]').exists()).toBe(false)
    expect(wrapper.find('[data-testid="auto-mode-enable"]').exists()).toBe(true)

    vi.useRealTimers()
  })

  it('auto mode does not suggest when selected snapshot is pinned', async () => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date('2025-02-06T10:00:00Z'))

    let indexCall = 0
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        indexCall += 1
        if (indexCall === 1) {
          return {
            ok: true,
            json: async () => ({
              version: 'v1',
              snapshots: [
                {
                  snapshot_id: 'latest',
                  snapshot_sha256: 'sha-latest',
                  created_at: '2025-01-03T00:00:00Z',
                  relative_path: 'data/snapshots/latest.json',
                  producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
                },
                {
                  snapshot_id: 'older',
                  snapshot_sha256: 'sha-older',
                  created_at: '2025-01-02T00:00:00Z',
                  relative_path: 'data/snapshots/older.json',
                  producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
                },
              ],
            }),
          }
        }
        return {
          ok: true,
          json: async () => ({
            version: 'v1',
            snapshots: [
              {
                snapshot_id: 'latest-new',
                snapshot_sha256: 'sha-new',
                created_at: '2025-01-04T00:00:00Z',
                relative_path: 'data/snapshots/latest-new.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
              {
                snapshot_id: 'older',
                snapshot_sha256: 'sha-older',
                created_at: '2025-01-02T00:00:00Z',
                relative_path: 'data/snapshots/older.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
            ],
          }),
        }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: { ok: true } },
          rendered: { generation_result: { text: 'ok' } },
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    await wrapper.get('[data-testid="auto-mode-enable"]').trigger('click')

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()

    await wrapper.get('[data-testid="pin-button"]').trigger('click')

    vi.setSystemTime(new Date('2025-02-06T10:05:00Z'))
    await (wrapper.vm as { refreshHistory: () => Promise<void> }).refreshHistory()
    await flushPromises()

    expect(wrapper.find('[data-testid="auto-mode-hint"]').exists()).toBe(false)

    vi.useRealTimers()
  })

  it('decision trace shows mode off with suggested false', async () => {
    mockFetch(async () => ({
      ok: true,
      json: async () => ({ version: 'v1', snapshots: [] }),
    }))

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const trace = wrapper.get('[data-testid="read-latest-decision-trace"]')
    expect(trace.text()).toContain('mode=off')
    expect(trace.text()).toContain('suggested=false')
  })

  it('decision trace shows suggest reason for index drift', async () => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date('2025-02-07T10:00:00Z'))

    let indexCall = 0
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        indexCall += 1
        if (indexCall === 1) {
          return {
            ok: true,
            json: async () => ({
              version: 'v1',
              snapshots: [
                {
                  snapshot_id: 'latest',
                  snapshot_sha256: 'sha-latest',
                  created_at: '2025-01-03T00:00:00Z',
                  relative_path: 'data/snapshots/latest.json',
                  producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
                },
                {
                  snapshot_id: 'older',
                  snapshot_sha256: 'sha-older',
                  created_at: '2025-01-02T00:00:00Z',
                  relative_path: 'data/snapshots/older.json',
                  producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
                },
              ],
            }),
          }
        }
        return {
          ok: true,
          json: async () => ({
            version: 'v1',
            snapshots: [
              {
                snapshot_id: 'latest-new',
                snapshot_sha256: 'sha-new',
                created_at: '2025-01-04T00:00:00Z',
                relative_path: 'data/snapshots/latest-new.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
              {
                snapshot_id: 'older',
                snapshot_sha256: 'sha-older',
                created_at: '2025-01-02T00:00:00Z',
                relative_path: 'data/snapshots/older.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
            ],
          }),
        }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: { ok: true } },
          rendered: { generation_result: { text: 'ok' } },
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    await wrapper.get('[data-testid="auto-mode-enable"]').trigger('click')

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()

    vi.setSystemTime(new Date('2025-02-07T10:05:00Z'))
    await (wrapper.vm as { refreshHistory: () => Promise<void> }).refreshHistory()
    await flushPromises()

    const trace = wrapper.get('[data-testid="read-latest-decision-trace"]')
    expect(trace.text()).toContain('mode=suggest')
    expect(trace.text()).toContain('suggested=true')
    expect(trace.text()).toContain('reason=index_drift')

    vi.useRealTimers()
  })

  it('decision trace shows suppressed_pinned when pinned', async () => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date('2025-02-08T10:00:00Z'))

    let indexCall = 0
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        indexCall += 1
        if (indexCall === 1) {
          return {
            ok: true,
            json: async () => ({
              version: 'v1',
              snapshots: [
                {
                  snapshot_id: 'latest',
                  snapshot_sha256: 'sha-latest',
                  created_at: '2025-01-03T00:00:00Z',
                  relative_path: 'data/snapshots/latest.json',
                  producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
                },
                {
                  snapshot_id: 'older',
                  snapshot_sha256: 'sha-older',
                  created_at: '2025-01-02T00:00:00Z',
                  relative_path: 'data/snapshots/older.json',
                  producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
                },
              ],
            }),
          }
        }
        return {
          ok: true,
          json: async () => ({
            version: 'v1',
            snapshots: [
              {
                snapshot_id: 'latest-new',
                snapshot_sha256: 'sha-new',
                created_at: '2025-01-04T00:00:00Z',
                relative_path: 'data/snapshots/latest-new.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
              {
                snapshot_id: 'older',
                snapshot_sha256: 'sha-older',
                created_at: '2025-01-02T00:00:00Z',
                relative_path: 'data/snapshots/older.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
            ],
          }),
        }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: { ok: true } },
          rendered: { generation_result: { text: 'ok' } },
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    await wrapper.get('[data-testid="auto-mode-enable"]').trigger('click')

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()

    await wrapper.get('[data-testid="pin-button"]').trigger('click')

    vi.setSystemTime(new Date('2025-02-08T10:05:00Z'))
    await (wrapper.vm as { refreshHistory: () => Promise<void> }).refreshHistory()
    await flushPromises()

    const trace = wrapper.get('[data-testid="read-latest-decision-trace"]')
    expect(trace.text()).toContain('reason=suppressed_pinned')
    expect(trace.text()).toContain('suggested=false')

    vi.useRealTimers()
  })

  it('decision trace shows latest without suggestion', async () => {
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return {
          ok: true,
          json: async () => ({
            version: 'v1',
            snapshots: [
              {
                snapshot_id: 'latest',
                snapshot_sha256: 'sha-latest',
                created_at: '2025-01-03T00:00:00Z',
                relative_path: 'data/snapshots/latest.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
            ],
          }),
        }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: { ok: true } },
          rendered: { generation_result: { text: 'ok' } },
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: { generation_result: { text: 'ok' } },
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const trace = wrapper.get('[data-testid="read-latest-decision-trace"]')
    expect(trace.text()).toContain('is_latest=true')
    expect(trace.text()).toContain('suggested=false')
  })

  it('updates refreshed time on force refresh', async () => {
    vi.useFakeTimers()
    vi.setSystemTime(new Date('2025-02-01T12:00:00Z'))

    let indexFetches = 0
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        indexFetches += 1
        return {
          ok: true,
          json: async () => ({
            version: 'v1',
            snapshots: [
              {
                snapshot_id: 'latest',
                snapshot_sha256: 'sha-latest',
                created_at: '2025-01-03T00:00:00Z',
                relative_path: 'data/snapshots/latest.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
            ],
          }),
        }
      }
      if (url.endsWith('/api/writingdesk/snapshots/latest')) {
        return {
          ok: true,
          json: async () => ({
            task_id: 'NS-PE-911-E2E-FullLoop-v1',
            payload_v3: { template_context: {} },
            rendered: {},
            meta: { prompt_blocks_result: { blocks: [] } },
          }),
        }
      }
      return { ok: false, json: async () => ({}) }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const refreshed = wrapper.get('[data-testid="index-refreshed-at"]')
    expect(refreshed.text()).toContain('2025-02-01T12:00:00.000Z')

    vi.setSystemTime(new Date('2025-02-01T12:05:00Z'))
    await wrapper.get('.refresh-button').trigger('click')
    await flushPromises()

    expect(refreshed.text()).toContain('2025-02-01T12:05:00.000Z')
    expect(indexFetches).toBe(2)

    vi.useRealTimers()
  })

  it('listSnapshots caches index between calls', async () => {
    let indexFetches = 0
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        indexFetches += 1
        return { ok: true, json: async () => ({ version: 'v1', snapshots: [] }) }
      }
      return { ok: false, json: async () => ({}) }
    })

    await listSnapshots()
    await listSnapshots()

    expect(indexFetches).toBe(1)
  })

  it('listSnapshots forceRefresh triggers a second fetch', async () => {
    let indexFetches = 0
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        indexFetches += 1
        return { ok: true, json: async () => ({ version: 'v1', snapshots: [] }) }
      }
      return { ok: false, json: async () => ({}) }
    })

    await listSnapshots()
    await listSnapshots({ forceRefresh: true })

    expect(indexFetches).toBe(2)
  })

  it('loadSnapshotById caches by snapshot_id', async () => {
    let snapshotFetches = 0
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/cached')) {
        snapshotFetches += 1
        return {
          ok: true,
          json: async () => ({
            task_id: 'NS-PE-911-E2E-FullLoop-v1',
            payload_v3: { template_context: {} },
            rendered: {},
            meta: {},
          }),
        }
      }
      return { ok: false, json: async () => ({}) }
    })

    await loadSnapshotById('cached')
    await loadSnapshotById('cached')

    expect(snapshotFetches).toBe(1)
  })

  it('loadSnapshotById caches null on 404', async () => {
    let snapshotFetches = 0
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/missing')) {
        snapshotFetches += 1
        return { ok: false, json: async () => ({}) }
      }
      return { ok: false, json: async () => ({}) }
    })

    await loadSnapshotById('missing')
    await loadSnapshotById('missing')

    expect(snapshotFetches).toBe(1)
  })

  it('loadSnapshotById forceRefresh re-fetches', async () => {
    let snapshotFetches = 0
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/refresh')) {
        snapshotFetches += 1
        return {
          ok: true,
          json: async () => ({
            task_id: 'NS-PE-911-E2E-FullLoop-v1',
            payload_v3: { template_context: {} },
            rendered: {},
            meta: {},
          }),
        }
      }
      return { ok: false, json: async () => ({}) }
    })

    await loadSnapshotById('refresh')
    await loadSnapshotById('refresh', { forceRefresh: true })

    expect(snapshotFetches).toBe(2)
  })

  it('viewer switches snapshots based on selection', async () => {
    let indexFetches = 0
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'first',
          snapshot_sha256: 'sha-first',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/first.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'second',
          snapshot_sha256: 'sha-second',
          created_at: '2025-01-01T00:00:00Z',
          relative_path: 'data/snapshots/second.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshots: Record<string, any> = {
      '/api/writingdesk/snapshots/first': {
        task_id: 'NS-PE-911-E2E-FullLoop-v1',
        payload_v3: { template_context: {} },
        rendered: { generation_result: { text: 'first' } },
        meta: { prompt_blocks_result: { blocks: [] } },
      },
      '/api/writingdesk/snapshots/second': {
        task_id: 'NS-PE-911-E2E-FullLoop-v1',
        payload_v3: { template_context: {} },
        rendered: { generation_result: { text: 'second' } },
        meta: { prompt_blocks_result: { blocks: [] } },
      },
    }

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        indexFetches += 1
        return { ok: true, json: async () => index }
      }
      if (snapshots[url]) {
        return { ok: true, json: async () => snapshots[url] }
      }
      return { ok: false, json: async () => ({}) }
    })

    const initialSnapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(initialSnapshot)
    await flushPromises()
    expect(indexFetches).toBe(1)

    expect(wrapper.text()).toContain('first')
    const options = wrapper.findAll('[data-testid="snapshot-history-select"] option')
    expect(options[0].text()).toContain('first')
    expect(options[0].text()).toContain('sha-first'.slice(0, 8))
    expect(options[0].text()).toContain('NS-PE-911-E2E-FullLoop-v1')
    expect(options[0].text()).toContain('\n')
    const detail = wrapper.get('[data-testid="snapshot-history-selected-detail"]')
    expect(detail.text()).toContain('first')
    expect(detail.text()).toContain('sha-first'.slice(0, 8))
    expect(detail.text()).toContain('NS-PE-911-E2E-FullLoop-v1')

    const select = wrapper.find('select')
    await select.setValue('second')
    await flushPromises()

    expect(wrapper.text()).toContain('second')
    expect(indexFetches).toBe(1)
    expect(detail.text()).toContain('second')
  })

  it('renders diff for two snapshots', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'a',
          snapshot_sha256: 'sha-a',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/a.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'b',
          snapshot_sha256: 'sha-b',
          created_at: '2025-01-01T00:00:00Z',
          relative_path: 'data/snapshots/b.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshots: Record<string, any> = {
      '/api/writingdesk/snapshots/a': {
        task_id: 'NS-PE-911-E2E-FullLoop-v1',
        payload_v3: { template_context: {} },
        rendered: {
          generation_result: { text: 'line1\nline2' },
          evaluation_preview: { text: 'score:1' },
        },
        meta: { prompt_blocks_result: { blocks: [] } },
      },
      '/api/writingdesk/snapshots/b': {
        task_id: 'NS-PE-911-E2E-FullLoop-v1',
        payload_v3: { template_context: {} },
        rendered: {
          generation_result: { text: 'line1\nline3' },
          evaluation_preview: { text: 'score:2' },
        },
        meta: { prompt_blocks_result: { blocks: [] } },
      },
    }

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (snapshots[url]) {
        return { ok: true, json: async () => snapshots[url] }
      }
      return { ok: false, json: async () => ({}) }
    })

    const initialSnapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(initialSnapshot)
    await flushPromises()

    expect(wrapper.text()).toContain('Snapshot Diff')
    expect(wrapper.text()).toContain('- line2')
    expect(wrapper.text()).toContain('+ line3')
    expect(wrapper.text()).toContain('- score:1')
    expect(wrapper.text()).toContain('+ score:2')
    const summary = wrapper.get('[data-testid="diff-summary"]')
    expect(summary.text()).toBe('+1  -1  ~1')
  })

  it('swaps diff A and B selections', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'alpha',
          snapshot_sha256: 'sha-alpha',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/alpha.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'beta',
          snapshot_sha256: 'sha-beta',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/beta.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: {} },
          rendered: {},
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    await wrapper.get('#snapshot-diff-a').setValue('alpha')
    await wrapper.get('#snapshot-diff-b').setValue('beta')

    const swapButton = wrapper.get('[data-testid="diff-swap-ab"]')
    expect(swapButton.attributes('disabled')).toBeUndefined()
    await swapButton.trigger('click')

    expect(wrapper.get('#snapshot-diff-a').element.value).toBe('beta')
    expect(wrapper.get('#snapshot-diff-b').element.value).toBe('alpha')
  })

  it('disables swap when diff selectors are unavailable', async () => {
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return {
          ok: true,
          json: async () => ({
            version: 'v1',
            snapshots: [
              {
                snapshot_id: 'solo',
                snapshot_sha256: 'sha-solo',
                created_at: '2025-01-03T00:00:00Z',
                relative_path: 'data/snapshots/solo.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
            ],
          }),
        }
      }
      if (url.endsWith('/api/writingdesk/snapshots/solo')) {
        return {
          ok: true,
          json: async () => ({
            task_id: 'NS-PE-911-E2E-FullLoop-v1',
            payload_v3: { template_context: {} },
            rendered: {},
            meta: { prompt_blocks_result: { blocks: [] } },
          }),
        }
      }
      return { ok: false, json: async () => ({}) }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const swapButton = wrapper.get('[data-testid="diff-swap-ab"]')
    expect(swapButton.attributes('disabled')).toBeDefined()
  })

  it('diffs current snapshot against latest', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'latest',
          snapshot_sha256: 'sha-latest',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/latest.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'older',
          snapshot_sha256: 'sha-older',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/older.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/latest')) {
        return {
          ok: true,
          json: async () => ({
            task_id: 'NS-PE-911-E2E-FullLoop-v1',
            payload_v3: { template_context: {} },
            rendered: {},
            meta: { prompt_blocks_result: { blocks: [] } },
          }),
        }
      }
      if (url.endsWith('/api/writingdesk/snapshots/older')) {
        return {
          ok: true,
          json: async () => ({
            task_id: 'NS-PE-911-E2E-FullLoop-v1',
            payload_v3: { template_context: {} },
            rendered: {},
            meta: { prompt_blocks_result: { blocks: [] } },
          }),
        }
      }
      return { ok: false, json: async () => ({}) }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('older')
    await flushPromises()

    const button = wrapper.get('[data-testid="diff-vs-latest"]')
    expect(button.attributes('disabled')).toBeUndefined()
    await button.trigger('click')

    expect(wrapper.get('#snapshot-diff-a').element.value).toBe('older')
    expect(wrapper.get('#snapshot-diff-b').element.value).toBe('latest')
  })

  it('disables diff vs latest when current is latest', async () => {
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return {
          ok: true,
          json: async () => ({
            version: 'v1',
            snapshots: [
              {
                snapshot_id: 'latest',
                snapshot_sha256: 'sha-latest',
                created_at: '2025-01-03T00:00:00Z',
                relative_path: 'data/snapshots/latest.json',
                producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
              },
            ],
          }),
        }
      }
      if (url.endsWith('/api/writingdesk/snapshots/latest')) {
        return {
          ok: true,
          json: async () => ({
            task_id: 'NS-PE-911-E2E-FullLoop-v1',
            payload_v3: { template_context: {} },
            rendered: {},
            meta: { prompt_blocks_result: { blocks: [] } },
          }),
        }
      }
      return { ok: false, json: async () => ({}) }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const button = wrapper.get('[data-testid="diff-vs-latest"]')
    expect(button.attributes('disabled')).toBeDefined()
  })

  it('compares pinned with current snapshot', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'pin',
          snapshot_sha256: 'sha-pin',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/pin.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'current',
          snapshot_sha256: 'sha-current',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/current.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshots: Record<string, any> = {
      '/api/writingdesk/snapshots/pin': {
        task_id: 'NS-PE-911-E2E-FullLoop-v1',
        payload_v3: { template_context: {} },
        rendered: { generation_result: { text: 'pin' } },
        meta: { prompt_blocks_result: { blocks: [] } },
      },
      '/api/writingdesk/snapshots/current': {
        task_id: 'NS-PE-911-E2E-FullLoop-v1',
        payload_v3: { template_context: {} },
        rendered: { generation_result: { text: 'current' } },
        meta: { prompt_blocks_result: { blocks: [] } },
      },
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (snapshots[url]) {
        return { ok: true, json: async () => snapshots[url] }
      }
      return { ok: false, json: async () => ({}) }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    await wrapper.get('[data-testid="pin-button"]').trigger('click')

    const select = wrapper.get('[data-testid="snapshot-history-select"]')
    await select.setValue('current')
    await flushPromises()

    const compareButton = wrapper.get('[data-testid="compare-with-pinned"]')
    expect(compareButton.attributes('disabled')).toBeUndefined()
    await compareButton.trigger('click')

    expect(wrapper.get('#snapshot-diff-a').element.value).toBe('pin')
    expect(wrapper.get('#snapshot-diff-b').element.value).toBe('current')
  })

  it('disables compare button when pinned snapshot is missing from list', async () => {
    const indexA = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'pin',
          snapshot_sha256: 'sha-pin',
          created_at: '2025-01-03T00:00:00Z',
          relative_path: 'data/snapshots/pin.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const indexB = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'current',
          snapshot_sha256: 'sha-current',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/current.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    let indexCall = 0
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        indexCall += 1
        return { ok: true, json: async () => (indexCall === 1 ? indexA : indexB) }
      }
      return {
        ok: true,
        json: async () => ({
          task_id: 'NS-PE-911-E2E-FullLoop-v1',
          payload_v3: { template_context: {} },
          rendered: {},
          meta: { prompt_blocks_result: { blocks: [] } },
        }),
      }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }
    const wrapper = mountViewer(snapshot)
    await flushPromises()
    await wrapper.get('[data-testid="pin-button"]').trigger('click')

    await wrapper.get('.refresh-button').trigger('click')
    await flushPromises()

    const compareButton = wrapper.get('[data-testid="compare-with-pinned"]')
    expect(compareButton.attributes('disabled')).toBeDefined()
  })

  it('shows N/A when diff inputs missing', async () => {
    mockFetch(async () => ({
      ok: true,
      json: async () => ({ version: 'v1', snapshots: [] }),
    }))

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    expect(wrapper.text()).toContain('Snapshot Diff')
    expect(wrapper.text()).toContain('N/A')
    const summary = wrapper.get('[data-testid="diff-summary"]')
    expect(summary.text()).toBe('N/A')
  })

  it('listSnapshots handles missing relative_path', async () => {
    mockFetch(async () => ({
      ok: true,
      json: async () => ({
        version: 'v1',
        snapshots: [
          {
            snapshot_id: 'missing-path',
            snapshot_sha256: 'sha-missing',
            created_at: '2025-01-03T00:00:00Z',
            producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
          },
        ],
      }),
    }))

    const result = await listSnapshots({ forceRefresh: true })
    expect(result[0].snapshot_id).toBe('missing-path')
    expect(result[0].relative_path).toBeUndefined()
  })

  it('renders N/A when producer_task_id or created_at is missing', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'missing-meta',
          snapshot_sha256: 'sha-meta',
          relative_path: 'data/snapshots/meta.json',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/meta')) {
        return {
          ok: true,
          json: async () => ({
            task_id: 'NS-PE-911-E2E-FullLoop-v1',
            payload_v3: { template_context: {} },
            rendered: {},
            meta: { prompt_blocks_result: { blocks: [] } },
          }),
        }
      }
      return { ok: false, json: async () => ({}) }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const option = wrapper.get('[data-testid="snapshot-history-select"] option')
    const lines = option.text().split('\n')
    expect(lines).toHaveLength(2)
    expect(lines[0]).toContain('missing-meta')
    expect(lines[0]).toContain('sha-meta'.slice(0, 8))
    expect(lines[1]).toContain('N/A')
    const detail = wrapper.get('[data-testid="snapshot-history-selected-detail"]')
    expect(detail.text()).toContain('missing-meta')
    expect(detail.text()).toContain('sha-meta'.slice(0, 8))
    expect(detail.text()).toContain('N/A')
  })

  it('shows N/A when index is missing', async () => {
    mockFetch(async () => ({ ok: false, json: async () => ({}) }))

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    expect(wrapper.text()).toContain('Snapshot History')
    expect(wrapper.text()).toContain('N/A')
  })

  it('exports snapshot content with correct filename', async () => {
    let lastAnchor: HTMLAnchorElement | null = null
    let lastBlobText = ''
    const createUrl = vi.spyOn(URL, 'createObjectURL').mockReturnValue('blob:mock')
    const revokeUrl = vi.spyOn(URL, 'revokeObjectURL').mockImplementation(() => {})
    const originalCreate = document.createElement.bind(document)
    const clickSpy = vi.fn()
    const originalBlob = global.Blob
    vi.stubGlobal(
      'Blob',
      function Blob(parts: Array<string | ArrayBuffer>) {
        lastBlobText = String(parts?.[0] ?? '')
        return { parts }
      } as unknown as typeof Blob,
    )
    vi.spyOn(document, 'createElement').mockImplementation((tagName) => {
      if (tagName === 'a') {
        const anchor = originalCreate('a') as HTMLAnchorElement
        anchor.click = clickSpy
        lastAnchor = anchor
        return anchor
      }
      return originalCreate(tagName)
    })

    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'exp',
          snapshot_sha256: 'sha-exp',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/exp.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshotBody = makeCanonicalSnapshot({
      snapshot_id: 'exp',
      snapshot_sha256: 'sha-exp',
      sha256: 'sha-exp',
      payload_v3: {
        template_context: {},
        evaluator_context: {
          text: 'score:1',
          revision_suggestions: ['tighten'],
          evaluator_hints: ['hook'],
        },
      },
      rendered: {
        generation_result: { text: 'hello world' },
        evaluation_preview: {
          text: 'score:1',
          revision_suggestions: ['tighten'],
          evaluator_hints: ['hook'],
        },
        revision_suggestions: ['WRONG_SOURCE'],
        evaluator_hints: ['WRONG_HINT'],
      },
      meta: {
        prompt_blocks_result: { blocks: [] },
        evaluation_source: 'payload_v3.evaluator_context',
        evaluation_hash: 'hash-exp',
      },
    })

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/exp')) {
        return { ok: true, json: async () => snapshotBody }
      }
      return { ok: false, json: async () => ({}) }
    })

    const wrapper = mountViewer(snapshotBody)
    await flushPromises()

    await wrapper.get('button.export-button').trigger('click')
    expect(clickSpy).toHaveBeenCalled()
    expect(createUrl).toHaveBeenCalled()
    expect(lastAnchor?.download).toBe('snapshot_exp.txt')

    expect(lastBlobText).toContain('snapshot_id: exp')
    expect(lastBlobText).toContain('snapshot_sha256: sha-exp')
    expect(lastBlobText).toContain('generation_result: hello world')
    expect(lastBlobText).toContain('evaluation_preview: score:1')
    expect(lastBlobText).toContain('revision_suggestions: tighten')
    expect(lastBlobText).toContain('evaluator_hints: hook')

    revokeUrl.mockRestore()
    vi.stubGlobal('Blob', originalBlob)
  })

  const parsePublishStats = (text: string) => {
    const match = text.match(/chars:\s*(\d+)\s*\|\s*chars\(no-ws\):\s*(\d+)\s*\|\s*lines:\s*(\d+)/)
    if (!match) {
      throw new Error('stats_missing')
    }
    return {
      char_count: Number(match[1]),
      char_count_no_ws: Number(match[2]),
      line_count: Number(match[3]),
    }
  }

  it('copies publish draft with required sections', async () => {
    const clipboardWrite = vi.fn()
    vi.stubGlobal('navigator', {
      platform: 'MacIntel',
      clipboard: {
        writeText: clipboardWrite,
      },
    })

    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'pub',
          snapshot_sha256: 'sha-pub',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/pub.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshotBody = makeCanonicalSnapshot({
      snapshot_id: 'pub',
      snapshot_sha256: 'sha-pub',
      sha256: 'sha-pub',
      payload_v3: {
        template_context: {},
        evaluator_context: {
          text: 'eval summary',
          revision_suggestions: [],
          evaluator_hints: ['hint-a', 'hint-b'],
        },
      },
      rendered: {
        generation_result: { text: 'draft body' },
        evaluation_preview: {
          text: 'eval summary',
          revision_suggestions: [],
          evaluator_hints: ['hint-a', 'hint-b'],
        },
        revision_suggestions: ['WRONG_SOURCE'],
        evaluator_hints: ['WRONG_HINT'],
      },
      meta: {
        prompt_blocks_result: { blocks: [] },
        evaluation_source: 'payload_v3.evaluator_context',
        evaluation_hash: 'hash-pub',
      },
    })

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/pub')) {
        return { ok: true, json: async () => snapshotBody }
      }
      return { ok: false, json: async () => ({}) }
    })

    const wrapper = mountViewer(snapshotBody)
    await flushPromises()

    await wrapper.get('[data-testid="publish-draft-preset"]').setValue('default')
    await wrapper.get('[data-testid="publish-draft-chapter-title"]').setValue('第1章 風起')
    await wrapper.get('[data-testid="copy-publish-draft"]').trigger('click')
    expect(clipboardWrite).toHaveBeenCalledTimes(1)
    const draftText = clipboardWrite.mock.calls[0][0] as string
    expect(draftText).toContain('# Draft')
    expect(draftText).toContain('snapshot_id: pub')
    expect(draftText).toContain('snapshot_sha256: sha-pub')
    const titleIndex = draftText.indexOf('# 第1章 風起')
    const contentIndex = draftText.indexOf('## Content')
    expect(titleIndex).toBeGreaterThan(contentIndex)
    expect(draftText).toContain('## Content')
    expect(draftText).toContain('draft body')
    expect(draftText).toContain('## Evaluation')
    expect(draftText).toContain('eval summary')
    expect(draftText).toContain('## Revision Hints')
    expect(draftText).toContain('N/A')
    expect(draftText).toContain('hint-a')
    expect(draftText).toContain('hint-b')

    const statsText = wrapper.get('[data-testid="publish-draft-stats"]').text()
    const stats = parsePublishStats(statsText)
    expect(stats.char_count).toBe(draftText.length)
    expect(stats.line_count).toBe(draftText.split(/\r?\n/).length)
    expect(stats.char_count_no_ws).toBe(draftText.replace(/\s+/g, '').length)
  })

  it('does not include chapter title when blank', async () => {
    const clipboardWrite = vi.fn()
    vi.stubGlobal('navigator', {
      platform: 'MacIntel',
      clipboard: {
        writeText: clipboardWrite,
      },
    })

    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'blank',
          snapshot_sha256: 'sha-blank',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/blank.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshotBody = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      sha256: 'sha-blank',
      payload_v3: { template_context: {} },
      rendered: { generation_result: { text: 'blank body' } },
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/blank')) {
        return { ok: true, json: async () => snapshotBody }
      }
      return { ok: false, json: async () => ({}) }
    })

    const wrapper = mountViewer(snapshotBody)
    await flushPromises()

    await wrapper.get('[data-testid="publish-draft-preset"]').setValue('default')
    await wrapper.get('[data-testid="publish-draft-chapter-title"]').setValue('   ')
    await wrapper.get('[data-testid="copy-publish-draft"]').trigger('click')
    const draftText = clipboardWrite.mock.calls[0][0] as string
    expect(draftText).not.toContain('# blank')
    const titleLines = draftText
      .split('\n')
      .filter((line) => line.startsWith('# ') && line !== '# Draft')
    expect(titleLines.length).toBe(0)
  })

  it('updates stats when chapter title changes', async () => {
    const clipboardWrite = vi.fn()
    vi.stubGlobal('navigator', {
      platform: 'MacIntel',
      clipboard: {
        writeText: clipboardWrite,
      },
    })

    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'stats',
          snapshot_sha256: 'sha-stats',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/stats.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshotBody = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      sha256: 'sha-stats',
      payload_v3: { template_context: {} },
      rendered: { generation_result: { text: 'stats body' } },
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/stats')) {
        return { ok: true, json: async () => snapshotBody }
      }
      return { ok: false, json: async () => ({}) }
    })

    const wrapper = mountViewer(snapshotBody)
    await flushPromises()

    await wrapper.get('[data-testid="publish-draft-preset"]').setValue('default')
    const statsNoTitle = parsePublishStats(
      wrapper.get('[data-testid="publish-draft-stats"]').text(),
    )

    await wrapper.get('[data-testid="publish-draft-chapter-title"]').setValue('第1章 風起')
    const statsWithTitle = parsePublishStats(
      wrapper.get('[data-testid="publish-draft-stats"]').text(),
    )

    expect(statsWithTitle.char_count).toBeGreaterThan(statsNoTitle.char_count)
  })

  it('copies clean publish draft without metadata', async () => {
    const clipboardWrite = vi.fn()
    vi.stubGlobal('navigator', {
      platform: 'MacIntel',
      clipboard: {
        writeText: clipboardWrite,
      },
    })

    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'clean',
          snapshot_sha256: 'sha-clean',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/clean.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshotBody = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      sha256: 'sha-clean',
      payload_v3: { template_context: {} },
      rendered: { generation_result: '' },
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/clean')) {
        return { ok: true, json: async () => snapshotBody }
      }
      return { ok: false, json: async () => ({}) }
    })

    const wrapper = mountViewer(snapshotBody)
    await flushPromises()

    await wrapper.get('[data-testid="publish-draft-preset"]').setValue('clean')
    await wrapper.get('[data-testid="copy-publish-draft"]').trigger('click')
    const draftText = clipboardWrite.mock.calls[0][0] as string
    expect(draftText).toBe('N/A')
    expect(draftText).not.toContain('# Draft')
    expect(draftText).not.toContain('snapshot_id:')
    expect(draftText).not.toContain('# 第1章 風起')

    const statsText = wrapper.get('[data-testid="publish-draft-stats"]').text()
    const stats = parsePublishStats(statsText)
    expect(stats.char_count).toBe(draftText.length)
  })

  it('copies clean normalized draft text', async () => {
    const clipboardWrite = vi.fn()
    vi.stubGlobal('navigator', {
      platform: 'MacIntel',
      clipboard: {
        writeText: clipboardWrite,
      },
    })

    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'norm',
          snapshot_sha256: 'sha-norm',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/norm.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshotBody = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      sha256: 'sha-norm',
      payload_v3: { template_context: {} },
      rendered: { generation_result: { text: ' \r\n\r\n\r\nA\r\n\r\n\r\n\r\nB\r\n\r\n' } },
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/norm')) {
        return { ok: true, json: async () => snapshotBody }
      }
      return { ok: false, json: async () => ({}) }
    })

    const wrapper = mountViewer(snapshotBody)
    await flushPromises()

    await wrapper.get('[data-testid="copy-clean-normalized"]').trigger('click')
    expect(clipboardWrite).toHaveBeenCalledTimes(1)
    const normalized = clipboardWrite.mock.calls[0][0] as string
    expect(normalized).not.toContain('\r\n')
    expect(normalized).toBe('A\n\nB')
    expect(normalized).not.toContain('# Draft')
    expect(normalized).not.toContain('snapshot_id:')
  })

  it('copies revision checklist with suggestions and hints', async () => {
    const clipboardWrite = vi.fn()
    vi.stubGlobal('navigator', {
      platform: 'MacIntel',
      clipboard: {
        writeText: clipboardWrite,
      },
    })

    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'rev',
          snapshot_sha256: 'sha-rev',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/rev.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshotBody = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      sha256: 'sha-rev',
      payload_v3: {
        template_context: {},
        evaluator_context: {
          revision_suggestions: ['tighten', 'fix pacing'],
          evaluator_hints: ['hook', 'clarity'],
        },
      },
      rendered: {
        evaluation_preview: {
          revision_suggestions: ['tighten', 'fix pacing'],
          evaluator_hints: ['hook', 'clarity'],
        },
        revision_suggestions: ['WRONG_SOURCE'],
        evaluator_hints: ['WRONG_HINT'],
      },
      meta: {
        prompt_blocks_result: { blocks: [] },
        evaluation_source: 'payload_v3.evaluator_context',
        evaluation_hash: 'hash-rev',
      },
      next_gen_seed: {
        enabled: false,
        source: 'evaluation_preview',
        revision_ref: null,
        intent: null,
        seed_payload_ref: null,
      },
    }

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/rev')) {
        return { ok: true, json: async () => snapshotBody }
      }
      return { ok: false, json: async () => ({}) }
    })

    const wrapper = mountViewer(snapshotBody)
    await flushPromises()

    await wrapper.get('[data-testid="copy-revision-checklist"]').trigger('click')
    const checklist = clipboardWrite.mock.calls[0][0] as string
    expect(checklist).toContain('# Revision Checklist')
    expect(checklist).toContain('snapshot_id: rev')
    expect(checklist).toContain('revision_meta.snapshot_id: rev')
    expect(checklist).toContain('revision_meta.evaluation_hash: hash-rev')
    expect(checklist).toContain('revision_meta.next_gen_candidate: false')
    expect(checklist).toContain('## Suggestions')
    expect(checklist).toContain('- [ ] tighten')
    expect(checklist).toContain('- [ ] fix pacing')
    expect(checklist).not.toContain('WRONG_SOURCE')
    expect(checklist).not.toMatch(/^\-\s\[\s\]\s*$/m)
    expect(checklist).toContain('## Evaluator Hints')
    expect(checklist).toContain('- [ ] hook')
    expect(checklist).toContain('- [ ] clarity')
    expect(checklist).not.toContain('WRONG_HINT')
  })

  it('uses N/A when revision lists are empty', async () => {
    const clipboardWrite = vi.fn()
    vi.stubGlobal('navigator', {
      platform: 'MacIntel',
      clipboard: {
        writeText: clipboardWrite,
      },
    })

    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'rev-empty',
          snapshot_sha256: 'sha-rev-empty',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/rev-empty.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshotBody = makeCanonicalSnapshot({
      snapshot_id: 'rev-empty',
      snapshot_sha256: 'sha-rev-empty',
      sha256: 'sha-rev-empty',
      payload_v3: {
        template_context: {},
        evaluator_context: {
          revision_suggestions: [],
          evaluator_hints: ['   '],
        },
      },
      rendered: {
        evaluation_preview: {
          revision_suggestions: [],
          evaluator_hints: ['   '],
        },
        revision_suggestions: ['WRONG_SOURCE'],
        evaluator_hints: ['WRONG_HINT'],
      },
      meta: {
        prompt_blocks_result: { blocks: [] },
        evaluation_source: 'payload_v3.evaluator_context',
        evaluation_hash: 'hash-rev-empty',
      },
    })

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/rev-empty')) {
        return { ok: true, json: async () => snapshotBody }
      }
      return { ok: false, json: async () => ({}) }
    })

    const wrapper = mountViewer(snapshotBody)
    await flushPromises()

    await wrapper.get('[data-testid="copy-revision-checklist"]').trigger('click')
    const checklist = clipboardWrite.mock.calls[0][0] as string
    expect(checklist).toContain('## Suggestions')
    expect(checklist).toContain('- [ ] N/A')
    expect(checklist).toContain('## Evaluator Hints')
    expect(checklist).toContain('- [ ] N/A')
  })

  it('copies revision prompt with ordered checklist', async () => {
    const clipboardWrite = vi.fn()
    vi.stubGlobal('navigator', {
      platform: 'MacIntel',
      clipboard: {
        writeText: clipboardWrite,
      },
    })

    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'prompt',
          snapshot_sha256: 'sha-prompt',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/prompt.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshotBody = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      sha256: 'sha-prompt',
      payload_v3: {
        template_context: {},
        evaluator_context: {
          revision_suggestions: ['a', 'b'],
          evaluator_hints: ['c', 'd'],
        },
      },
      rendered: {
        evaluation_preview: {
          revision_suggestions: ['a', 'b'],
          evaluator_hints: ['c', 'd'],
        },
        revision_suggestions: ['WRONG_A'],
        evaluator_hints: ['WRONG_C'],
      },
      meta: {
        prompt_blocks_result: { blocks: [] },
        evaluation_source: 'payload_v3.evaluator_context',
        evaluation_hash: 'hash-prompt',
      },
      next_gen_seed: {
        enabled: false,
        source: 'evaluation_preview',
        revision_ref: null,
        intent: null,
        seed_payload_ref: null,
      },
    }

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/prompt')) {
        return { ok: true, json: async () => snapshotBody }
      }
      return { ok: false, json: async () => ({}) }
    })

    const wrapper = mountViewer(snapshotBody)
    await flushPromises()

    await wrapper.get('[data-testid="revision-style-guide"]').setValue('Tight prose')
    await wrapper.get('[data-testid="revision-persona-guardrails"]').setValue('No OOC actions')
    await wrapper.get('[data-testid="copy-revision-prompt"]').trigger('click')
    const promptText = clipboardWrite.mock.calls[0][0] as string
    expect(promptText).toContain('# Revision Prompt')
    expect(promptText).toContain('snapshot_id: prompt')
    expect(promptText).toContain(
      'Constraints: keep meaning, improve clarity, do not add new plot points.',
    )
    expect(promptText).toContain('Style Guide: Tight prose')
    expect(promptText).toContain('Persona Guardrails: No OOC actions')
    expect(promptText).toContain('revision_meta.snapshot_id: prompt')
    expect(promptText).toContain('revision_meta.evaluation_hash: hash-prompt')
    expect(promptText).toContain('revision_meta.next_gen_candidate: false')
    const checklistLines = promptText
      .split('\n')
      .filter((line) => line.startsWith('- '))
    expect(checklistLines).toEqual(['- a', '- b', '- c', '- d'])
    expect(promptText).not.toContain('WRONG_A')
    expect(promptText).not.toContain('WRONG_C')
  })

  it('uses N/A when revision prompt checklist is empty', async () => {
    const clipboardWrite = vi.fn()
    vi.stubGlobal('navigator', {
      platform: 'MacIntel',
      clipboard: {
        writeText: clipboardWrite,
      },
    })

    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'prompt-empty',
          snapshot_sha256: 'sha-prompt-empty',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/prompt-empty.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshotBody = makeCanonicalSnapshot({
      snapshot_id: 'prompt-empty',
      snapshot_sha256: 'sha-prompt-empty',
      sha256: 'sha-prompt-empty',
      payload_v3: {
        template_context: {},
        evaluator_context: {
          revision_suggestions: [],
          evaluator_hints: ['  '],
        },
      },
      rendered: {
        evaluation_preview: {
          revision_suggestions: [],
          evaluator_hints: ['  '],
        },
        revision_suggestions: ['WRONG_SOURCE'],
        evaluator_hints: ['WRONG_HINT'],
      },
      meta: {
        prompt_blocks_result: { blocks: [] },
        evaluation_source: 'payload_v3.evaluator_context',
        evaluation_hash: 'hash-prompt-empty',
      },
    })

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/prompt-empty')) {
        return { ok: true, json: async () => snapshotBody }
      }
      return { ok: false, json: async () => ({}) }
    })

    const wrapper = mountViewer(snapshotBody)
    await flushPromises()

    await wrapper.get('[data-testid="revision-style-guide"]').setValue('   ')
    await wrapper.get('[data-testid="revision-persona-guardrails"]').setValue('')
    await wrapper.get('[data-testid="copy-revision-prompt"]').trigger('click')
    const promptText = clipboardWrite.mock.calls[0][0] as string
    expect(promptText).toContain('Style Guide: N/A')
    expect(promptText).toContain('Persona Guardrails: N/A')
    const checklistLines = promptText
      .split('\n')
      .filter((line) => line.startsWith('- '))
    expect(checklistLines).toEqual(['- N/A'])
  })

  it('copies publish + revision bundle', async () => {
    const clipboardWrite = vi.fn()
    vi.stubGlobal('navigator', {
      platform: 'MacIntel',
      clipboard: {
        writeText: clipboardWrite,
      },
    })

    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'bundle',
          snapshot_sha256: 'sha-bundle',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/bundle.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshotBody = makeCanonicalSnapshot({
      snapshot_id: 'bundle',
      snapshot_sha256: 'sha-bundle',
      sha256: 'sha-bundle',
      payload_v3: {
        template_context: {},
        evaluator_context: {
          revision_suggestions: ['fix pacing'],
          evaluator_hints: ['clarity'],
        },
      },
      rendered: {
        generation_result: { text: 'bundle content' },
        evaluation_preview: {
          revision_suggestions: ['fix pacing'],
          evaluator_hints: ['clarity'],
        },
        revision_suggestions: ['WRONG_SOURCE'],
        evaluator_hints: ['WRONG_HINT'],
      },
      meta: {
        prompt_blocks_result: { blocks: [] },
        evaluation_source: 'payload_v3.evaluator_context',
        evaluation_hash: 'hash-bundle',
      },
    })

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/bundle')) {
        return { ok: true, json: async () => snapshotBody }
      }
      return { ok: false, json: async () => ({}) }
    })

    const wrapper = mountViewer(snapshotBody)
    await flushPromises()

    await wrapper.get('[data-testid="publish-draft-preset"]').setValue('default')
    await wrapper.get('[data-testid="revision-style-guide"]').setValue('Tight prose')
    await wrapper.get('[data-testid="revision-persona-guardrails"]').setValue('No OOC actions')
    await wrapper.get('[data-testid="copy-bundle-publish-revision"]').trigger('click')

    const bundleText = clipboardWrite.mock.calls[0][0] as string
    expect(bundleText).toContain('# Bundle')
    expect(bundleText).toContain('## Publish Draft')
    expect(bundleText).toContain('## Revision Prompt')
    expect(bundleText).toContain('bundle content')
    expect(bundleText).toContain(
      'Constraints: keep meaning, improve clarity, do not add new plot points.',
    )
    expect(bundleText).toContain('- fix pacing')
    expect(bundleText).toContain('- clarity')
  })

  it('shows relative_path and copies to clipboard', async () => {
    const clipboardWrite = vi.fn()
    vi.stubGlobal('navigator', {
      platform: 'MacIntel',
      clipboard: {
        writeText: clipboardWrite,
      },
    })

    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'path-snap',
          snapshot_sha256: 'sha-path',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/path.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshotBody = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      sha256: 'sha-path',
      payload_v3: { template_context: {} },
      rendered: { generation_result: { text: 'path' } },
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/path')) {
        return { ok: true, json: async () => snapshotBody }
      }
      return { ok: false, json: async () => ({}) }
    })

    const wrapper = mountViewer(snapshotBody)
    await flushPromises()

    expect(wrapper.text()).toContain('data/snapshots/path.json')
    await wrapper.get('button.copy-button').trigger('click')
    expect(clipboardWrite).toHaveBeenCalledWith('data/snapshots/path.json')

    await wrapper.get('[data-testid=\"open-hint-row\"] button.copy-button').trigger('click')
    expect(clipboardWrite).toHaveBeenCalledWith('open -R "PROJECT_ROOT/data/snapshots/path.json"')
  })

  it('shows N/A when relative_path missing', async () => {
    vi.stubGlobal('navigator', {
      platform: 'MacIntel',
      clipboard: {
        writeText: vi.fn(),
      },
    })
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'path-missing',
          snapshot_sha256: 'sha-missing',
          created_at: '2025-01-02T00:00:00Z',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshotBody = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      sha256: 'sha-missing',
      payload_v3: { template_context: {} },
      rendered: { generation_result: { text: 'path' } },
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/path-missing')) {
        return { ok: true, json: async () => snapshotBody }
      }
      return { ok: false, json: async () => ({}) }
    })

    const wrapper = mountViewer(snapshotBody)
    await flushPromises()

    expect(wrapper.text()).toContain('Snapshot Path')
    expect(wrapper.text()).toContain('N/A')
  })

  it('pins and unpins snapshot without affecting selection', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'pin-a',
          snapshot_sha256: 'sha-a',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/pin-a.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'pin-b',
          snapshot_sha256: 'sha-b',
          created_at: '2025-01-01T00:00:00Z',
          relative_path: 'data/snapshots/pin-b.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    const snapshots: Record<string, any> = {
      '/api/writingdesk/snapshots/pin-a': {
        task_id: 'NS-PE-911-E2E-FullLoop-v1',
        sha256: 'sha-a',
        payload_v3: { template_context: {} },
        rendered: { generation_result: { text: 'alpha' } },
        meta: { prompt_blocks_result: { blocks: [] } },
      },
      '/api/writingdesk/snapshots/pin-b': {
        task_id: 'NS-PE-911-E2E-FullLoop-v1',
        sha256: 'sha-b',
        payload_v3: { template_context: {} },
        rendered: { generation_result: { text: 'beta' } },
        meta: { prompt_blocks_result: { blocks: [] } },
      },
    }

    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (snapshots[url]) {
        return { ok: true, json: async () => snapshots[url] }
      }
      return { ok: false, json: async () => ({}) }
    })

    const initialSnapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      sha256: 'sha-a',
      payload_v3: { template_context: {} },
      rendered: { generation_result: { text: 'alpha' } },
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(initialSnapshot)
    await flushPromises()

    await wrapper.get('[data-testid="pin-button"]').trigger('click')
    expect(wrapper.text()).toContain('Pinned Snapshot')
    expect(wrapper.text()).toContain('sha-a')
    expect(wrapper.text()).toContain('alpha')

    const select = wrapper.find('select')
    await select.setValue('pin-b')
    await flushPromises()

    expect(wrapper.text()).toContain('sha-a')
    expect(wrapper.text()).toContain('alpha')
    expect(wrapper.text()).toContain('beta')

    await wrapper.get('[data-testid="unpin-button"]').trigger('click')
    expect(wrapper.text()).toContain('N/A')
  })

  it('refresh button re-fetches the index', async () => {
    let indexFetches = 0
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'first',
          snapshot_sha256: 'sha-first',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/first.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        indexFetches += 1
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/first')) {
        return {
          ok: true,
          json: async () => ({
            task_id: 'NS-PE-911-E2E-FullLoop-v1',
            payload_v3: { template_context: {} },
            rendered: { generation_result: { text: 'first' } },
            meta: { prompt_blocks_result: { blocks: [] } },
          }),
        }
      }
      return { ok: false, json: async () => ({}) }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()
    expect(indexFetches).toBe(1)

    await wrapper.get('button.refresh-button').trigger('click')
    await flushPromises()

    expect(indexFetches).toBe(2)
  })

  it('filters snapshot list by keyword and restores', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'alpha',
          snapshot_sha256: 'aaaaaaaa',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/alpha.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
        {
          snapshot_id: 'beta',
          snapshot_sha256: 'bbbbbbbb',
          created_at: '2025-01-01T00:00:00Z',
          relative_path: 'data/snapshots/beta.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/alpha')) {
        return {
          ok: true,
          json: async () => ({
            task_id: 'NS-PE-911-E2E-FullLoop-v1',
            payload_v3: { template_context: {} },
            rendered: { generation_result: { text: 'alpha' } },
            meta: { prompt_blocks_result: { blocks: [] } },
          }),
        }
      }
      if (url.endsWith('/api/writingdesk/snapshots/beta')) {
        return {
          ok: true,
          json: async () => ({
            task_id: 'NS-PE-911-E2E-FullLoop-v1',
            payload_v3: { template_context: {} },
            rendered: { generation_result: { text: 'beta' } },
            meta: { prompt_blocks_result: { blocks: [] } },
          }),
        }
      }
      return { ok: false, json: async () => ({}) }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const search = wrapper.get('[data-testid=\"snapshot-history-search\"]')
    await search.setValue('beta')
    await flushPromises()

    const options = wrapper.findAll('[data-testid="snapshot-history-select"] option')
    expect(options.length).toBe(1)
    expect(options[0].text()).toContain('beta')

    await search.setValue('')
    await flushPromises()

    const resetOptions = wrapper.findAll('[data-testid="snapshot-history-select"] option')
    expect(resetOptions.length).toBe(2)
  })

  it('shows No matches when search has no results', async () => {
    const index = {
      version: 'v1',
      snapshots: [
        {
          snapshot_id: 'alpha',
          snapshot_sha256: 'aaaaaaaa',
          created_at: '2025-01-02T00:00:00Z',
          relative_path: 'data/snapshots/alpha.json',
          producer_task_id: 'NS-PE-911-E2E-FullLoop-v1',
        },
      ],
    }
    mockFetch(async (input) => {
      const url = String(input)
      if (url.endsWith('/api/writingdesk/snapshots/index')) {
        return { ok: true, json: async () => index }
      }
      if (url.endsWith('/api/writingdesk/snapshots/alpha')) {
        return {
          ok: true,
          json: async () => ({
            task_id: 'NS-PE-911-E2E-FullLoop-v1',
            payload_v3: { template_context: {} },
            rendered: { generation_result: { text: 'alpha' } },
            meta: { prompt_blocks_result: { blocks: [] } },
          }),
        }
      }
      return { ok: false, json: async () => ({}) }
    })

    const snapshot = {
      task_id: 'NS-PE-911-E2E-FullLoop-v1',
      payload_v3: { template_context: {} },
      rendered: {},
      meta: { prompt_blocks_result: { blocks: [] } },
    }

    const wrapper = mountViewer(snapshot)
    await flushPromises()

    const search = wrapper.get('[data-testid=\"snapshot-history-search\"]')
    await search.setValue('nope')
    await flushPromises()

    expect(wrapper.text()).toContain('No matches')
  })
})
