<template>
  <div class="bg-white border border-gray-200 rounded-lg shadow p-4 space-y-3">
    <div class="flex items-center justify-between">
      <h3 class="text-md font-semibold text-gray-800">Evaluator Preview</h3>
      <span class="text-xs text-gray-500">consume-only</span>
    </div>

    <div v-if="!evaluatorContext" class="text-sm text-gray-500">
      Not available
    </div>

    <div v-else class="space-y-3">
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-2">
        <div
          v-for="metric in metrics"
          :key="metric.key"
          class="border border-gray-200 rounded-md p-2"
        >
          <div class="flex items-center justify-between text-xs text-gray-500">
            <span>{{ metric.label }}</span>
            <span v-if="metric.value?.score !== undefined" class="font-semibold text-gray-800">
              {{ metric.value.score }}
            </span>
          </div>
          <p class="text-xs text-gray-600 mt-1 line-clamp-2">
            {{ metric.value?.rationale || '無摘要' }}
          </p>
        </div>
      </div>

      <div
        v-if="overallScore !== null"
        class="text-sm text-gray-700"
      >
        Overall score: <span class="font-semibold">{{ overallScore }}</span>
      </div>
    </div>

    <div v-if="warnings?.length" class="space-y-1">
      <h4 class="text-sm font-semibold text-gray-800">Warnings</h4>
      <ul class="list-disc list-inside space-y-1 text-xs text-gray-700">
        <li v-for="(warn, idx) in warnings" :key="idx">
          <span v-if="typeof warn === 'string'">{{ warn }}</span>
          <span v-else>{{ stringify(warn) }}</span>
        </li>
      </ul>
    </div>

    <div v-if="decisionTrace" class="space-y-1">
      <h4 class="text-sm font-semibold text-gray-800">Decision Trace</h4>
      <p v-if="decisionTrace.explain_summary" class="text-xs text-gray-700">
        {{ decisionTrace.explain_summary }}
      </p>
      <pre v-else class="text-xs text-gray-700 bg-gray-50 border border-gray-200 rounded p-2 overflow-auto max-h-40">
{{ stringify(decisionTrace) }}
      </pre>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const DIMENSION_KEYS = ['hook_strength', 'pacing_tightness', 'conflict_intensity', 'emotional_curve', 'clarity_coherence'] as const

type DimensionKey = (typeof DIMENSION_KEYS)[number]

interface SceneScore {
  score?: number
  rationale?: string
  evidence?: string[]
}

type SceneScores = Partial<Record<DimensionKey, SceneScore>>

const props = defineProps<{
  evaluatorContext?: {
    overall_score?: number
    mode?: string
    scene_scores?: SceneScores
  } | null
  warnings?: unknown[] | null
  decisionTrace?: Record<string, any> | null
}>()

const metrics = computed(() => {
  const scores = props.evaluatorContext?.scene_scores || {}
  return DIMENSION_KEYS.map(key => ({
    key,
    label: key,
    value: scores[key],
  }))
})

const overallScore = computed(() => props.evaluatorContext?.overall_score ?? null)

const stringify = (val: unknown) => {
  try {
    return JSON.stringify(val, null, 2)
  } catch {
    return String(val)
  }
}
</script>
