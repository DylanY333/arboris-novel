<template>
  <div class="max-w-5xl mx-auto p-6 space-y-6">
    <section class="bg-white rounded-2xl shadow p-6 space-y-4">
      <header>
        <h2 class="text-2xl font-semibold text-slate-900">三模型委員會 · 控制台</h2>
        <p class="text-sm text-slate-500">估算成本、啟動審議並查看最近的決策紀錄。</p>
      </header>

<div class="grid gap-4 md:grid-cols-2">
        <div class="space-y-1">
          <label class="text-sm font-medium text-slate-600">Project ID</label>
          <input v-model="form.projectId" type="text" class="input" placeholder="例如 proj_xxx" />
        </div>
        <div class="space-y-1">
          <label class="text-sm font-medium text-slate-600">Chapter ID（可選）</label>
          <input v-model="form.chapterId" type="number" min="1" class="input" placeholder="僅針對特定章節時填寫" />
        </div>
        <div class="space-y-1 md:col-span-2">
          <label class="text-sm font-medium text-slate-600">Topic</label>
          <input v-model="form.topic" type="text" class="input" placeholder="例如：第 8 章節奏調整" />
        </div>
        <div>
          <label class="text-sm font-medium text-slate-600">Prompt 字數（字元）</label>
          <input v-model.number="form.promptChars" type="number" min="0" class="input" />
        </div>
        <div>
          <label class="text-sm font-medium text-slate-600">預期輸出字數（單詞）</label>
          <input v-model.number="form.completionWords" type="number" min="0" class="input" />
        </div>
      </div>

      <div class="grid gap-4 lg:grid-cols-2 mt-6">
        <div>
          <label class="text-sm font-medium text-slate-600">Briefing JSON（可選）</label>
          <textarea
            v-model="briefingInput"
            class="w-full min-h-[160px] rounded-2xl border border-slate-200 px-4 py-3 font-mono text-xs text-slate-700 focus:outline-none focus:ring-2 focus:ring-indigo-100"
            placeholder='{"agenda":["審查章節節奏","確認角色動機"],"risk_flags":["主角動機疲弱"]}'
          ></textarea>
          <p v-if="briefingError" class="text-xs text-rose-600 mt-1">{{ briefingError }}</p>
          <p v-else class="text-xs text-slate-500 mt-1">貼入結構化 JSON，可自動轉為 TOON 並估算 Token 節省。</p>
        </div>
        <div class="rounded-2xl border border-slate-200 bg-slate-50 p-4">
          <p class="text-xs uppercase tracking-wide text-slate-500 mb-3">Briefing JSON → TOON</p>
          <div v-if="briefingPreview.state === 'ready'" class="space-y-3 text-sm">
            <div class="flex items-center justify-between">
              <span>JSON Tokens</span>
              <strong>{{ briefingPreview.jsonTokens }}</strong>
            </div>
            <div class="flex items-center justify-between">
              <span>TOON Tokens</span>
              <strong>{{ briefingPreview.toonTokens }}</strong>
            </div>
            <div class="flex items-center justify-between">
              <span>節省</span>
              <strong :class="briefingPreview.savedTokens >= 0 ? 'text-emerald-600' : 'text-rose-600'">
                {{ briefingPreview.savedTokens }} / {{ briefingPreview.savedPercent }}%
              </strong>
            </div>
            <details class="bg-white rounded-xl border border-slate-200 p-3">
              <summary class="text-xs text-slate-500 cursor-pointer">預覽 TOON</summary>
              <pre class="mt-2 text-xs text-slate-700 whitespace-pre-wrap">{{ briefingPreview.toonOutput }}</pre>
            </details>
          </div>
          <p v-else-if="briefingPreview.state === 'error'" class="text-xs text-amber-600">{{ briefingPreview.message }}</p>
          <p v-else class="text-xs text-slate-400">尚未輸入 Briefing JSON。</p>
        </div>
      </div>

      <div class="flex flex-wrap gap-3 text-sm items-center">
        <button class="btn-secondary" :disabled="disableActions" @click="handlePreview">
          {{ councilStore.loading ? '預估中…' : '成本預估' }}
        </button>
        <button class="btn-primary" :disabled="disableActions" @click="handleRun">
          {{ councilStore.loading ? '執行中…' : '啟動審議' }}
        </button>
        <button class="btn-outline" :disabled="!form.projectId || councilStore.loading" @click="loadLogs">
          重新載入紀錄
        </button>
        <span v-if="councilStore.error" class="text-rose-600">{{ councilStore.error }}</span>
        <span v-if="actionMessage" class="text-emerald-600">{{ actionMessage }}</span>
      </div>

      <div v-if="councilStore.lastEstimate" class="rounded-xl border border-slate-200 bg-slate-50 p-4 space-y-2 text-sm">
        <div class="flex items-center justify-between">
          <span class="font-semibold text-slate-800">估算結果</span>
          <span class="text-slate-500">
            {{ councilStore.lastEstimate.estimate?.currency || 'USD' }}
          </span>
        </div>
        <p class="text-slate-600">
          Tokens: {{ councilStore.lastEstimate.estimate?.total_tokens ?? '—' }} /
          Cost: {{ formattedCost }}
        </p>
        <p
          v-if="councilStore.lastEstimate.warnings.length"
          class="text-xs text-amber-600"
        >
          {{ councilStore.lastEstimate.warnings.join('；') }}
        </p>
      </div>
    </section>

    <section class="bg-white rounded-2xl shadow p-6 space-y-4">
      <header class="flex items-center justify-between gap-3 flex-wrap">
        <div>
          <h3 class="text-xl font-semibold text-slate-900">最近審議紀錄</h3>
          <p class="text-sm text-slate-500">顯示最新 10 筆，包含成本與決議。</p>
        </div>
        <button class="btn-outline" :disabled="!form.projectId || councilStore.loading" @click="loadLogs">
          刷新
        </button>
      </header>
      <div v-if="!councilStore.logs.length" class="text-sm text-slate-500">
        尚無紀錄，請先完成一次審議。
      </div>
      <div
        v-for="log in councilStore.logs"
        :key="log.id"
        class="border border-slate-200 rounded-xl p-4 space-y-2"
      >
        <div class="flex items-center justify-between text-xs text-slate-500">
          <span>Log #{{ log.id }} · {{ new Date(log.created_at).toLocaleString() }}</span>
          <span class="font-semibold text-slate-700">{{ log.decision || 'pending' }}</span>
        </div>
        <p class="text-slate-800 text-sm font-medium">{{ log.topic }}</p>
        <p class="text-xs text-slate-500">
          Tokens {{ log.token_prompt + log.token_completion }} · Cost {{ Number(log.cost).toFixed(6) }}
        </p>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useCouncilStore } from '@/stores/council'

import { encode } from '@toon-format/toon'
import { estimateTokenCount } from 'tokenx'

const councilStore = useCouncilStore()

const form = ref({
  projectId: '',
  chapterId: '',
  topic: '',
  promptChars: 400,
  completionWords: 200,
})

const actionMessage = ref('')
const briefingInput = ref(
  '{\n  "agenda": [\n    "審查章節節奏","確認角色動機"\n  ],\n  "risk_flags": [\n    "角色動機可能疲弱"\n  ],\n  "success_metrics": [\n    "交付具體節奏調整建議","產出補強角色弧光的方案"\n  ]\n}'
)
const briefingError = ref<string | null>(null)

const disableActions = computed(() => !form.value.projectId || councilStore.loading || Boolean(briefingError.value))
const chapterIdNumber = computed(() => {
  const val = Number(form.value.chapterId)
  return Number.isFinite(val) && val > 0 ? val : undefined
})

const parsedBriefing = computed(() => {
  if (!briefingInput.value.trim()) {
    briefingError.value = null
    return null
  }
  try {
    const parsed = JSON.parse(briefingInput.value)
    briefingError.value = null
    return parsed
  } catch (error) {
    briefingError.value = error instanceof Error ? error.message : 'JSON 解析失敗'
    return null
  }
})

type BriefingPreviewState =
  | { state: 'empty' }
  | { state: 'error'; message: string }
  | {
    state: 'ready'
    prettyJson: string
    toonOutput: string
    jsonTokens: number
    toonTokens: number
    savedTokens: number
    savedPercent: number
  }

const briefingPreview = computed<BriefingPreviewState>(() => {
  if (!briefingInput.value.trim()) {
    return { state: 'empty' }
  }
  if (briefingError.value) {
    return { state: 'error', message: briefingError.value }
  }
  const parsed = parsedBriefing.value
  if (!parsed) {
    return { state: 'empty' }
  }
  try {
    const prettyJson = JSON.stringify(parsed, null, 2)
    const toonOutput = encode(parsed, { indent: 2, keyFolding: 'safe' })
    const jsonTokens = estimateTokenCount(prettyJson)
    const toonTokens = estimateTokenCount(toonOutput)
    const savedTokens = jsonTokens - toonTokens
    const savedPercent = jsonTokens > 0 ? Number(((savedTokens / jsonTokens) * 100).toFixed(1)) : 0
    return {
      state: 'ready',
      prettyJson,
      toonOutput,
      jsonTokens,
      toonTokens,
      savedTokens,
      savedPercent,
    }
  } catch (error) {
    return {
      state: 'error',
      message: error instanceof Error ? error.message : 'TOON 轉換失敗',
    }
  }
})

const basePayload = computed(() => ({
  project_id: form.value.projectId,
  chapter_id: chapterIdNumber.value,
  topic: form.value.topic || '小說章節審議',
  prompt_chars: form.value.promptChars,
  expected_output_words: form.value.completionWords,
}))

const runPayload = computed(() => ({
  ...basePayload.value,
  briefing: parsedBriefing.value || undefined,
}))

const formattedCost = computed(() => {
  const result = councilStore.lastEstimate?.estimate
  if (!result) return '—'
  return result.cost ? result.cost.toFixed(6) : '0'
})

const handlePreview = async () => {
  try {
    await councilStore.preview(basePayload.value)
    actionMessage.value = '已完成成本預估'
  } catch {
    actionMessage.value = ''
  }
}

const handleRun = async () => {
  try {
    await councilStore.run({
      ...runPayload.value,
      decision: 'pending',
    })
    actionMessage.value = '審議已啟動'
  } catch {
    actionMessage.value = ''
  }
}

const loadLogs = async () => {
  if (!form.value.projectId) return
  try {
    await councilStore.fetchLogs(form.value.projectId, chapterIdNumber.value)
    actionMessage.value = '紀錄已刷新'
  } catch {
    actionMessage.value = ''
  }
}
</script>
