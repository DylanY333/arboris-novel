<template>
  <div class="p-6 sm:p-10 bg-slate-50 min-h-screen">
    <div class="max-w-6xl mx-auto space-y-6">
      <div class="flex flex-col lg:flex-row lg:items-center justify-between gap-4">
        <div>
          <h1 class="text-3xl font-bold text-slate-800">Token Dashboard</h1>
          <p class="text-slate-500 mt-1">估算、檢視並治理跨專案 Token 成本</p>
        </div>
        <div class="flex gap-3">
          <router-link
            to="/resource-planner"
            class="px-4 py-2 rounded-lg border border-slate-200 bg-white text-slate-600 text-sm hover:bg-slate-100"
          >
            Resource Planner
          </router-link>
          <router-link
            to="/workspace"
            class="px-4 py-2 rounded-lg border border-slate-200 bg-white text-slate-600 text-sm hover:bg-slate-100"
          >
            返回工作台
          </router-link>
        </div>
      </div>

      <section class="bg-white rounded-2xl border border-slate-100 shadow-sm p-6 space-y-4">
        <div class="flex items-center justify-between">
          <div>
            <h2 class="text-xl font-semibold text-slate-800">估算 Token 開銷</h2>
            <p class="text-sm text-slate-500">快速評估本次生成的 Token 開銷並留存紀錄</p>
          </div>
          <button
            class="text-sm px-4 py-2 rounded-lg border border-slate-200 text-slate-600 hover:bg-slate-100"
            @click="resetEstimate"
          >
            重置表單
          </button>
        </div>
        <form class="grid md:grid-cols-2 gap-4" @submit.prevent="submitEstimate">
          <div>
            <label class="text-sm font-medium text-slate-600">專案 ID</label>
            <input
              v-model="estimateForm.projectId"
              type="text"
              class="w-full rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400"
              placeholder="可留空僅做試算"
            />
          </div>
          <div>
            <label class="text-sm font-medium text-slate-600">章節 ID</label>
            <input
              v-model="estimateForm.chapterId"
              type="text"
              class="w-full rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400"
              placeholder="可留空"
            />
          </div>
          <div>
            <label class="text-sm font-medium text-slate-600">模型</label>
            <input
              v-model="estimateForm.model"
              type="text"
              class="w-full rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400"
            />
          </div>
          <div>
            <label class="text-sm font-medium text-slate-600">Prompt 字數（字元）</label>
            <input
              v-model.number="estimateForm.promptChars"
              type="number"
              min="0"
              class="w-full rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400"
            />
          </div>
          <div>
            <label class="text-sm font-medium text-slate-600">上下文字元清單（逗號分隔）</label>
            <input
              v-model="estimateForm.contextChars"
              type="text"
              class="w-full rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400"
              placeholder="500,800,600"
            />
          </div>
          <div>
            <label class="text-sm font-medium text-slate-600">預期輸出字數（單詞）</label>
            <input
              v-model.number="estimateForm.expectedWords"
              type="number"
              min="0"
              class="w-full rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400"
            />
          </div>
          <div class="md:col-span-2 flex flex-wrap gap-3 items-center">
            <button
              type="submit"
              class="px-5 py-2 rounded-lg bg-slate-800 text-white text-sm font-semibold hover:bg-slate-900 transition disabled:opacity-60"
              :disabled="estimateLoading"
            >
              {{ estimateLoading ? '估算中…' : '估算' }}
            </button>
            <button
              type="button"
              class="px-5 py-2 rounded-lg border border-slate-300 text-slate-600 text-sm font-semibold hover:bg-slate-100 transition disabled:opacity-60"
              :disabled="estimateLoading || !estimateResult"
              @click="recordEstimate"
            >
              將本次估算記錄入庫
            </button>
            <p v-if="error" class="text-sm text-rose-500">{{ error }}</p>
          </div>
        </form>

        <div v-if="estimateResult" class="rounded-xl border border-slate-200 bg-slate-50 p-4 grid md:grid-cols-3 gap-4">
          <div>
            <p class="text-xs uppercase text-slate-400">預估成本</p>
            <p class="text-2xl font-semibold text-slate-800">
              {{ estimateResult.cost.toFixed(4) }} {{ estimateResult.currency }}
            </p>
            <p class="text-xs text-slate-500">總 Tokens：{{ estimateResult.total_tokens }}</p>
          </div>
          <div>
            <p class="text-xs uppercase text-slate-400">輸入/上下文</p>
            <p class="text-lg font-semibold text-slate-700">{{ estimateResult.prompt_tokens + estimateResult.context_tokens }}</p>
            <p class="text-xs text-slate-500">Prompt：{{ estimateResult.prompt_tokens }} ｜ Context：{{ estimateResult.context_tokens }}</p>
          </div>
          <div>
            <p class="text-xs uppercase text-slate-400">輸出</p>
            <p class="text-lg font-semibold text-slate-700">{{ estimateResult.completion_tokens }}</p>
            <p v-if="estimateResult.warnings.length" class="text-xs text-amber-600 mt-1">
              {{ estimateResult.warnings[0] }}
            </p>
          </div>
        </div>
      </section>

      <section class="grid lg:grid-cols-2 gap-6">
        <div class="bg-white rounded-2xl border border-slate-100 shadow-sm p-6 space-y-4">
          <div class="flex items-center justify-between">
            <div>
              <h2 class="text-xl font-semibold text-slate-800">成本概覽</h2>
              <p class="text-sm text-slate-500">含月度預算與專案進度；顯示分階段用量 (plan/context/write/eval/council)</p>
            </div>
            <button class="text-sm text-slate-500 underline" @click="refreshSummary">刷新</button>
          </div>
          <div v-if="summary" class="grid grid-cols-2 gap-4">
            <div class="rounded-xl border border-slate-200 bg-slate-50 p-4">
              <p class="text-xs uppercase tracking-wide text-slate-400">專案累計</p>
              <p class="text-2xl font-semibold text-slate-800">{{ summary.total_cost.toFixed(4) }} USD</p>
              <p class="text-xs text-slate-500">Tokens：{{ summary.total_tokens.toFixed(0) }}</p>
            </div>
            <div class="rounded-xl border border-slate-200 bg-slate-50 p-4">
              <p class="text-xs uppercase tracking-wide text-slate-400">本月累計</p>
              <p class="text-2xl font-semibold text-slate-800">{{ summary.monthly_cost.toFixed(4) }} USD</p>
              <p class="text-xs text-slate-500">Tokens：{{ summary.monthly_tokens.toFixed(0) }}</p>
            </div>
            <div class="rounded-xl border border-slate-200 bg-slate-50 p-4 col-span-2" v-if="summary.budget">
              <p class="text-xs uppercase tracking-wide text-slate-400">預算狀態</p>
              <p class="text-sm text-slate-600">
                專案達成率：{{ formatRatio(summary.budget.project_ratio) }} ｜ 月度達成率：{{ formatRatio(summary.budget.monthly_ratio) }}
              </p>
            </div>
            <div
              v-if="contextSavings"
              class="rounded-xl border border-emerald-200 bg-emerald-50 p-4 col-span-2 text-emerald-900"
            >
              <p class="text-xs uppercase tracking-wide">JSON→TOON 節省</p>
              <p class="text-sm">
                已統計 <strong>{{ contextSavings.samples }}</strong> 次上下文封包：
                節省 <strong>{{ formatNumber(contextSavings.delta_chars) }}</strong> 字元
                （{{ contextSavings.delta_percent.toFixed(2) }}%）
              </p>
              <p class="text-xs text-emerald-700 mt-1">
                JSON {{ formatNumber(contextSavings.json_chars) }} → TOON {{ formatNumber(contextSavings.toon_chars) }}
              </p>
            </div>
            <div v-if="stageBreakdown" class="rounded-xl border border-slate-200 bg-white p-4 col-span-2">
              <p class="text-xs uppercase tracking-wide text-slate-400 mb-2">分階段用量</p>
              <div class="space-y-2">
                <div
                  v-for="stage in stageKeys"
                  :key="stage"
                  class="space-y-1"
                >
                  <div class="flex items-center justify-between text-xs text-slate-500">
                    <span class="uppercase">{{ stage }}</span>
                    <span>{{ stageBreakdown[stage].cost.toFixed(4) }} USD · {{ stageBreakdown[stage].records }} 次</span>
                  </div>
                  <div class="h-2 rounded-full bg-slate-100 overflow-hidden">
                    <div
                      class="h-full bg-indigo-500"
                      :style="{ width: `${stageBarWidth(stage)}%` }"
                    ></div>
                  </div>
                  <p class="text-xs text-slate-600">
                    Tokens：{{ formatNumber(stageBreakdown[stage].tokens) }}
                  </p>
                </div>
              </div>
              <div class="mt-3 flex gap-3">
                <button class="btn-outline" @click="exportStageBreakdown">匯出 CSV</button>
              </div>
            </div>
          </div>
          <p v-else class="text-sm text-slate-400">尚無 Token 使用紀錄</p>
        </div>

        <div class="bg-white rounded-2xl border border-slate-100 shadow-sm p-6 space-y-4">
          <div class="flex items-center justify-between">
            <h2 class="text-xl font-semibold text-slate-800">使用記錄</h2>
            <div class="flex flex-wrap gap-2 w-full md:w-auto">
              <input
                v-model="usageFilters.projectId"
                class="flex-1 min-w-[160px] rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400 text-sm"
                placeholder="專案 ID (必填)"
              />
              <input
                v-model="usageFilters.stage"
                class="flex-1 min-w-[160px] rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400 text-sm"
                placeholder="Stage (例如 inspiration.generate)"
              />
              <input
                v-model="usageFilters.flow"
                class="flex-1 min-w-[160px] rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400 text-sm"
                placeholder="Flow (write/evaluation/council/extraction)"
              />
              <input
                v-model="usageFilters.model"
                class="flex-1 min-w-[140px] rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400 text-sm"
                placeholder="Model"
              />
              <input
                v-model="usageFilters.since"
                type="datetime-local"
                class="flex-1 min-w-[180px] rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400 text-sm"
                placeholder="起始時間"
              />
              <input
                v-model="usageFilters.provider"
                class="flex-1 min-w-[140px] rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400 text-sm"
                placeholder="Provider"
              />
              <button
                class="px-4 py-2 rounded-lg bg-slate-800 text-white text-sm hover:bg-slate-900 transition disabled:opacity-60"
                :disabled="usageLoading"
                @click="loadUsage"
              >
                {{ usageLoading ? '載入中…' : '載入' }}
              </button>
              <button
                class="px-4 py-2 rounded-lg border border-slate-200 text-slate-600 text-sm hover:bg-slate-100 transition disabled:opacity-60"
                :disabled="!usageRecords.length"
                @click="exportUsage('csv')"
              >
                匯出 CSV
              </button>
              <button
                class="px-4 py-2 rounded-lg border border-slate-200 text-slate-600 text-sm hover:bg-slate-100 transition disabled:opacity-60"
                :disabled="!usageRecords.length"
                @click="exportUsage('json')"
              >
                匯出 JSON
              </button>
            </div>
          </div>
          <div v-if="usageRecords.length" class="overflow-x-auto">
            <table class="min-w-full text-sm text-left">
              <thead class="text-xs uppercase text-slate-500 border-b border-slate-200">
                <tr>
                  <th class="px-3 py-2">時間</th>
                  <th class="px-3 py-2">模型</th>
                  <th class="px-3 py-2">Cost</th>
                  <th class="px-3 py-2">Tokens</th>
                  <th class="px-3 py-2">Stage</th>
                  <th class="px-3 py-2">Flow</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-slate-100">
                <tr v-for="item in usageRecords" :key="item.id" class="text-slate-700">
                  <td class="px-3 py-2">{{ new Date(item.occurred_at).toLocaleString() }}</td>
                  <td class="px-3 py-2">{{ item.provider }}/{{ item.model }}</td>
                  <td class="px-3 py-2">{{ item.cost.toFixed(4) }} {{ item.currency }}</td>
                  <td class="px-3 py-2">{{ item.total_tokens }}</td>
                  <td class="px-3 py-2">{{ item.metadata?.stage || item.stage || '—' }}</td>
                  <td class="px-3 py-2">{{ item.metadata?.flow || '—' }}</td>
                </tr>
              </tbody>
            </table>
          </div>
          <p v-else class="text-sm text-slate-400">尚無資料或尚未指定專案 ID。</p>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { useTokenMeterStore } from '@/stores/tokenMeter'

const store = useTokenMeterStore()

const estimateForm = reactive({
  projectId: '',
  chapterId: '',
  model: 'gpt-4o-mini',
  promptChars: 1200,
  contextChars: '',
  expectedWords: 800,
})

const usageFilters = reactive({
  projectId: '',
  provider: '',
  model: '',
  stage: '',
  flow: '',
  since: ''
})

const estimateLoading = computed(() => store.loadingEstimate)
const usageLoading = computed(() => store.loadingUsage)
const summary = computed(() => store.summary)
const contextSavings = computed(() => summary.value?.context_savings || null)
const stageBreakdown = computed(() => summary.value?.stage_breakdown || null)
const stageKeys = computed(() => (stageBreakdown.value ? Object.keys(stageBreakdown.value) : []))
const stageMaxTokens = computed(() => {
  if (!stageBreakdown.value) return 0
  return Math.max(...Object.values(stageBreakdown.value).map((s: any) => s.tokens || 0), 0)
})
const estimateResult = computed(() => store.estimate)
const usageRecords = computed(() => store.usage.items)
const error = computed(() => store.error)

const parseContextChars = (value: string) => {
  if (!value.trim()) return []
  return value
    .split(',')
    .map((item) => Number(item.trim()))
    .filter((num) => Number.isFinite(num) && num > 0)
}

const submitEstimate = async () => {
  await store.estimateTokens({
    project_id: estimateForm.projectId || undefined,
    chapter_id: estimateForm.chapterId ? Number(estimateForm.chapterId) : undefined,
    model: estimateForm.model,
    prompt_chars: estimateForm.promptChars,
    context_chars: parseContextChars(estimateForm.contextChars),
    expected_output_words: estimateForm.expectedWords,
  })
}

const recordEstimate = async () => {
  if (!estimateResult.value || !estimateForm.projectId) return
  await store.recordUsage({
    project_id: estimateForm.projectId,
    chapter_id: estimateForm.chapterId ? Number(estimateForm.chapterId) : undefined,
    provider: estimateResult.value.provider,
    model: estimateResult.value.model,
    prompt_tokens: estimateResult.value.prompt_tokens,
    completion_tokens: estimateResult.value.completion_tokens,
    context_tokens: estimateResult.value.context_tokens,
    cost_override: estimateResult.value.cost,
    metadata: { source: 'dashboard' },
  })
  await loadUsage()
  await refreshSummary()
}

const loadUsage = async () => {
  if (!usageFilters.projectId) {
    store.error = '請輸入專案 ID'
    return
  }
  await store.loadUsage({
    project_id: usageFilters.projectId,
    limit: 20,
    provider: usageFilters.provider || undefined,
    model: usageFilters.model || undefined,
    stage: usageFilters.stage || undefined,
    flow: usageFilters.flow || undefined,
    since: usageFilters.since || undefined,
  })
}

const refreshSummary = async () => {
  await store.loadSummary(usageFilters.projectId || undefined)
}

const resetEstimate = () => {
  estimateForm.projectId = ''
  estimateForm.chapterId = ''
  estimateForm.model = 'gpt-4o-mini'
  estimateForm.promptChars = 1200
  estimateForm.contextChars = ''
  estimateForm.expectedWords = 800
}

const formatRatio = (value?: number | null) => {
  if (!value && value !== 0) return '—'
  return `${(value * 100).toFixed(1)}%`
}

const formatNumber = (value: number) => {
  return value.toLocaleString()
}

const exportStageBreakdown = () => {
  if (!stageBreakdown.value) return
  const rows: (string | number)[][] = [['stage', 'tokens', 'cost', 'records']]
  for (const stage of Object.keys(stageBreakdown.value)) {
    const row = stageBreakdown.value[stage]
    rows.push([stage, row.tokens, row.cost, row.records])
  }
  const csv = rows.map((r) => r.join(',')).join('\n')
  const blob = new Blob([csv], { type: 'text/csv' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `token_stage_breakdown.csv`
  a.click()
  URL.revokeObjectURL(url)
}

const stageBarWidth = (stage: string) => {
  if (!stageBreakdown.value) return 0
  const max = stageMaxTokens.value || 1
  const tokens = stageBreakdown.value[stage]?.tokens || 0
  return Math.min(100, (tokens / max) * 100)
}

const exportUsage = (format: 'csv' | 'json') => {
  if (!usageRecords.value.length) return
  store
    .exportUsage(
      usageFilters.projectId || '',
      2000,
      format,
      usageFilters.since || undefined,
      usageFilters.stage || undefined,
      usageFilters.flow || undefined,
    )
    .then((data) => {
    if (format === 'json') {
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `token_usage_${usageFilters.projectId || 'export'}.json`
      a.click()
      URL.revokeObjectURL(url)
    } else {
      const blob = data as Blob
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `token_usage_${usageFilters.projectId || 'export'}.csv`
      a.click()
      URL.revokeObjectURL(url)
    }
  })
}
</script>
