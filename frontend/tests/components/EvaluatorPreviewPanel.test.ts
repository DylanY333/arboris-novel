import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import EvaluatorPreviewPanel from '@/components/EvaluatorPreviewPanel.vue'

describe('EvaluatorPreviewPanel', () => {
  it('renders Not available when evaluatorContext missing', () => {
    const wrapper = mount(EvaluatorPreviewPanel, {
      props: {
        evaluatorContext: null,
        warnings: null,
        decisionTrace: null,
      },
    })

    expect(wrapper.text()).toContain('Not available')
  })

  it('renders five canonical dimension labels when evaluatorContext present', () => {
    const dimensionKeys = [
      'hook_strength',
      'pacing_tightness',
      'conflict_intensity',
      'emotional_curve',
      'clarity_coherence',
    ]
    const wrapper = mount(EvaluatorPreviewPanel, {
      props: {
        evaluatorContext: {
          overall_score: 80,
          scene_scores: {
            hook_strength: { score: 8, rationale: 'good hook' },
            pacing_tightness: { score: 7, rationale: 'steady pacing' },
            conflict_intensity: { score: 6, rationale: 'conflict noted' },
            emotional_curve: { score: 7, rationale: 'emotional flow' },
            clarity_coherence: { score: 9, rationale: 'clear' },
          },
        },
        warnings: null,
        decisionTrace: null,
      },
    })

    const text = wrapper.text()
    dimensionKeys.forEach(key => {
      expect(text).toContain(key)
    })
    expect(wrapper.findAll('.border').length).toBe(dimensionKeys.length + 1) // includes outer card
  })

  it('shows warnings only when provided', () => {
    const warningMessage = 'warning present'
    const wrapper = mount(EvaluatorPreviewPanel, {
      props: {
        evaluatorContext: null,
        warnings: [warningMessage],
        decisionTrace: null,
      },
    })

    expect(wrapper.text()).toContain('Warnings')
    expect(wrapper.text()).toContain(warningMessage)
  })

  it('shows decision trace only when provided', () => {
    const explainSummary = 'trace summary'
    const wrapper = mount(EvaluatorPreviewPanel, {
      props: {
        evaluatorContext: null,
        warnings: null,
        decisionTrace: { explain_summary: explainSummary },
      },
    })

    expect(wrapper.text()).toContain('Decision Trace')
    expect(wrapper.text()).toContain(explainSummary)
  })

  it('hides warnings and decision trace when not provided', () => {
    const wrapper = mount(EvaluatorPreviewPanel, {
      props: {
        evaluatorContext: {
          scene_scores: {
            hook_strength: { score: 8, rationale: 'good hook' },
          },
        },
        warnings: null,
        decisionTrace: null,
      },
    })

    expect(wrapper.text()).not.toContain('Warnings')
    expect(wrapper.text()).not.toContain('Decision Trace')
  })
})
