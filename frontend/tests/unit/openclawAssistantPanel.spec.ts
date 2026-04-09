import { flushPromises, mount } from '@vue/test-utils'
import { beforeEach, describe, expect, it, vi } from 'vitest'

import WDOpenClawAssistantPanel from '@/components/writing-desk/WDOpenClawAssistantPanel.vue'
import {
  buildOpenClawAssistantPlan,
  createHook,
  fetchHookStats,
} from '@/api/openclawAssistant'

vi.mock('@/api/openclawAssistant', () => ({
  buildOpenClawAssistantPlan: vi.fn(),
  createHook: vi.fn(),
  fetchHookStats: vi.fn(),
}))

describe('WDOpenClawAssistantPanel', () => {
  beforeEach(() => {
    vi.resetAllMocks()
    vi.mocked(fetchHookStats).mockResolvedValue({
      total: 4,
      open: 2,
      resolved: 1,
      overdue: 1,
    })
  })

  it('renders Chinese-first six intents and safety aliases', async () => {
    const wrapper = mount(WDOpenClawAssistantPanel, {
      props: {
        projectId: 'proj-1',
        chapterId: 'ch-1',
      },
    })

    await flushPromises()

    expect(wrapper.text()).toContain('Lisa 寫作助理')
    expect(wrapper.text()).toContain('研究勘查')
    expect(wrapper.text()).toContain('大綱規劃')
    expect(wrapper.text()).toContain('正文草擬')
    expect(wrapper.text()).toContain('重寫修補')
    expect(wrapper.text()).toContain('鉤子修補')
    expect(wrapper.text()).toContain('提示詞審查')
    expect(wrapper.text()).toContain('快照唯讀')
    expect(wrapper.text()).toContain('受治理執行')
    expect(vi.mocked(fetchHookStats)).toHaveBeenCalledTimes(1)
  })

  it('submits prompt review intent and renders governed fields', async () => {
    vi.mocked(buildOpenClawAssistantPlan).mockResolvedValue({
      intent: 'prompt_review',
      intent_label_zh: '提示詞審查',
      assistant_plan: ['validate_request:prompt_review', 'emit_evidence_ref'],
      prompt_blocks: [{ block_type: 'system', content: 'SYSTEM' }],
      tool_calls: [{ tool: 'prompt_governance_matrix_v2', mode: 'guarded_review', reason: 'prepare' }],
      memory_reads: [{ scope: 'prompt_family_bundle', ref: 'prompt-family:proj-1', reason: 'compare' }],
      risk_flags: ['prompt_review_requires_reviewer_verdict'],
      hook_actions: [],
      mutation_plan_ref: {
        plan_id: 'oc-mutation-proj-1-prompt_review',
        mode: 'execute_guarded',
        writeback: 'proposal_only',
        requires_reviewer_verdict: true,
      },
      rollbackability: {
        status: '可回滾',
        rollback_required: true,
        snapshot_ref: 'rollback:proj-1:prompt_review',
      },
      evidence_ref: {
        evidence_id: 'oc-assist-123',
        safety_mode: 'execute_guarded',
      },
      safety_mode: 'execute_guarded',
    })

    const wrapper = mount(WDOpenClawAssistantPanel, {
      props: {
        projectId: 'proj-1',
        chapterId: 'ch-1',
      },
    })

    await wrapper.get('[data-testid=\"lisa-intent-select\"]').setValue('prompt_review')
    await wrapper.get('[data-testid=\"lisa-safety-select\"]').setValue('execute_guarded')
    await wrapper.get('[data-testid=\"lisa-brief-input\"]').setValue('請檢查這一章的提示詞 proposal')
    await wrapper.get('[data-testid=\"lisa-run-button\"]').trigger('click')
    await flushPromises()

    expect(vi.mocked(buildOpenClawAssistantPlan)).toHaveBeenCalledWith(
      expect.objectContaining({
        project_id: 'proj-1',
        chapter_id: 'ch-1',
        intent: 'prompt_review',
        safety_mode: 'execute_guarded',
      }),
    )
    expect(wrapper.get('[data-testid=\"lisa-result\"]').text()).toContain('提示詞審查')
    expect(wrapper.text()).toContain('prompt_review_requires_reviewer_verdict')
    expect(wrapper.text()).toContain('proposal_only')
    expect(wrapper.text()).toContain('可回滾')
    expect(wrapper.text()).toContain('oc-assist-123')
  })

  it('creates hook and reloads stats', async () => {
    vi.mocked(createHook).mockResolvedValue({ ok: true })

    const wrapper = mount(WDOpenClawAssistantPanel, {
      props: {
        projectId: 'proj-1',
        chapterId: 'ch-9',
      },
    })

    await flushPromises()
    await wrapper.get('[data-testid=\"lisa-hook-button\"]').trigger('click')
    await flushPromises()

    expect(vi.mocked(createHook)).toHaveBeenCalledWith(
      'ch-9',
      expect.objectContaining({
        introduced_chapter: 'ch-9',
      }),
    )
    expect(vi.mocked(fetchHookStats)).toHaveBeenCalledTimes(2)
  })
})
