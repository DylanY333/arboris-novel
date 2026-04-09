import { flushPromises, mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

const mocked = vi.hoisted(() => ({
  push: vi.fn(),
  importAPI: {
    uploadNovelFile: vi.fn(),
    triggerExtraction: vi.fn(),
    getExtractionResult: vi.fn(),
    getImportHistory: vi.fn(),
    previewPlan: vi.fn(),
    cancelImport: vi.fn(),
    clearPartial: vi.fn(),
  },
  resourceStore: {
    createCharacter: vi.fn(),
    createWorldSetting: vi.fn(),
    fetchAll: vi.fn(),
    filters: {},
  },
}))

vi.mock('vue-router', async () => {
  const actual = await vi.importActual<typeof import('vue-router')>('vue-router')
  return {
    ...actual,
    useRouter: () => ({ push: mocked.push }),
  }
})

vi.mock('@/api/import', async () => {
  const actual = await vi.importActual<typeof import('@/api/import')>('@/api/import')
  return {
    ...actual,
    importAPI: mocked.importAPI,
  }
})

vi.mock('@/stores/resourceLibrary', () => ({
  useResourceLibraryStore: () => mocked.resourceStore,
}))

import NovelImport from '@/views/NovelImport.vue'

const defaultOptions = {
  extract_characters: true,
  extract_world_settings: true,
  extract_relationships: true,
  extract_timeline: false,
  extract_plot_points: false,
  custom_dimensions: ['skill_tree', 'hooks_top3', 'golden_lines'],
}

const makeNovelDecompBlock = (overrides: Record<string, unknown> = {}) => ({
  status: 'completed',
  invariant_id: 'NS-DATA-INGEST-INVARIANT-001',
  canonical_ingest_path: 'backend/app/services/rag/ingest_pipeline.py::run_ingest_pipeline',
  documents_prepared: 3,
  ingest_report: {
    total_documents: 3,
    total_chunks: 3,
    total_embedded: 3,
    success: true,
  },
  ...overrides,
})

const makeRecord = (overrides: Record<string, unknown> = {}) => ({
  id: 7,
  user_id: 1,
  project_id: 'proj-import',
  filename: 'novel.txt',
  file_size: 128,
  file_format: 'txt',
  extraction_status: 'pending',
  extraction_result: { options: defaultOptions },
  dimension_status: null,
  progress_percent: 0,
  current_chunk: 0,
  total_chunks: 0,
  new_chunk_count: 0,
  cached_chunk_count: 0,
  created_at: '2026-03-18T08:00:00Z',
  ...overrides,
})

const mountView = async () => {
  const pinia = createPinia()
  setActivePinia(pinia)
  const wrapper = mount(NovelImport, {
    global: {
      plugins: [pinia],
      stubs: {
        ResourceSelector: true,
      },
    },
  })
  await flushPromises()
  return wrapper
}

beforeEach(() => {
  vi.clearAllMocks()
  mocked.importAPI.getImportHistory.mockResolvedValue([])
  mocked.importAPI.getExtractionResult.mockResolvedValue(makeRecord())
  mocked.importAPI.previewPlan.mockResolvedValue({
    import_id: 7,
    chunk_count: 1,
    expected_requests: 1,
    cached_requests: 0,
    new_requests: 1,
    tasks: [],
  })
  mocked.importAPI.cancelImport.mockResolvedValue(makeRecord({ extraction_status: 'canceled' }))
  mocked.importAPI.clearPartial.mockResolvedValue(makeRecord({ extraction_status: 'pending' }))
})

describe('NovelImport.vue author-facing runtime closure', () => {
  it('shows a manual trigger control for pending imports', async () => {
    mocked.importAPI.getImportHistory.mockResolvedValueOnce([makeRecord()])

    const wrapper = await mountView()

    expect(wrapper.find('[data-testid="manual-trigger-7"]').exists()).toBe(true)
    expect(wrapper.text()).toContain('手動拆解')
  })

  it('drives the manual trigger path and renders the runtime chain panel from novel_decomp', async () => {
    const pendingRecord = makeRecord()
    const completedRecord = makeRecord({
      extraction_status: 'completed',
      extraction_result: {
        options: defaultOptions,
        novel_decomp: makeNovelDecompBlock(),
      },
    })
    mocked.importAPI.getImportHistory
      .mockResolvedValueOnce([pendingRecord])
      .mockResolvedValueOnce([completedRecord])
    mocked.importAPI.triggerExtraction.mockResolvedValue(completedRecord)

    const wrapper = await mountView()
    await wrapper.get('[data-testid="manual-trigger-7"]').trigger('click')
    await flushPromises()

    expect(mocked.importAPI.triggerExtraction).toHaveBeenCalledWith(7, defaultOptions)
    expect(wrapper.find('[data-testid="runtime-chain-panel"]').exists()).toBe(true)
    expect(wrapper.text()).toContain('NS-DATA-INGEST-INVARIANT-001')
    expect(wrapper.text()).toContain('backend/app/services/rag/ingest_pipeline.py::run_ingest_pipeline')
  })

  it('shows an explicit failure state when a completed import is missing novel_decomp proof', async () => {
    mocked.importAPI.getImportHistory.mockResolvedValueOnce([
      makeRecord({
        extraction_status: 'completed',
        extraction_result: {
          options: defaultOptions,
          mapping: {
            project_id: 'proj-import',
            import_id: 7,
            relations_written: 1,
            plot_nodes_written: 1,
            plot_edges_written: 1,
            storylines_written: 1,
          },
        },
      }),
    ])

    const wrapper = await mountView()

    expect(wrapper.find('[data-testid="runtime-chain-failure"]').exists()).toBe(true)
    expect(wrapper.find('[data-testid="runtime-chain-panel"]').exists()).toBe(false)
    expect(wrapper.text()).toContain('runtime chain proof 缺失')
  })
})
