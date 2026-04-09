<template>
  <div class="bg-white border border-gray-200 rounded-lg shadow p-4 space-y-3" data-testid="lisa-panel">
    <div class="flex items-center justify-between">
      <div>
        <h3 class="text-md font-semibold text-gray-800">Lisa 寫作助理</h3>
        <p class="text-xs text-gray-500">受治理模式，僅提供可審核、可回滾的建議</p>
      </div>
      <span class="text-xs text-gray-500">Novel System UX alias</span>
    </div>

    <div class="grid grid-cols-2 gap-2">
      <label class="text-xs text-gray-600">意圖</label>
      <select v-model="intent" class="border rounded px-2 py-1 text-sm" data-testid="lisa-intent-select">
        <option v-for="option in intentOptions" :key="option.value" :value="option.value">
          {{ option.label }}
        </option>
      </select>

      <label class="text-xs text-gray-600">安全模式</label>
      <select v-model="safetyMode" class="border rounded px-2 py-1 text-sm" data-testid="lisa-safety-select">
        <option value="snapshot_only">快照唯讀（snapshot_only）</option>
        <option value="execute_guarded">受治理執行（execute_guarded）</option>
      </select>
    </div>

    <div class="rounded border border-gray-200 bg-gray-50 p-3 text-xs text-gray-600 space-y-1">
      <div>當前意圖：{{ selectedIntentLabel }}</div>
      <div>當前安全模式：{{ safetyLabels[safetyMode] }}</div>
      <div>提示：正式寫回仍需 reviewer verdict 與 evidence。</div>
    </div>

    <textarea
      v-model="chapterBrief"
      class="w-full border rounded px-3 py-2 text-sm"
      rows="3"
      placeholder="輸入章節需求、需要修補的鉤子或要審查的提示詞上下文"
      data-testid="lisa-brief-input"
    />

    <div class="flex items-center gap-2">
      <button class="px-3 py-2 bg-indigo-600 text-white rounded-md text-sm" :disabled="loading" data-testid="lisa-run-button" @click="runAssistant">
        生成 Lisa 建議
      </button>
      <button class="px-3 py-2 bg-emerald-600 text-white rounded-md text-sm" :disabled="loading || !chapterId" data-testid="lisa-hook-button" @click="createHookFromDraft">
        建立鉤子
      </button>
      <button class="px-3 py-2 bg-gray-100 border border-gray-300 rounded-md text-sm" :disabled="loading" data-testid="lisa-reload-button" @click="reloadAll">
        重新統計
      </button>
    </div>

    <div class="text-xs text-gray-600" v-if="stats" data-testid="lisa-stats">
      鉤子統計：total={{ stats.total }} open={{ stats.open }} resolved={{ stats.resolved }} overdue={{ stats.overdue }}
    </div>

    <div class="rounded border border-gray-200 bg-gray-50 p-3 space-y-2" data-testid="lisa-hook-list">
      <div class="flex items-center justify-between">
        <p class="text-xs font-semibold text-gray-700">鉤子管理</p>
        <div class="flex items-center gap-2">
          <select v-model="hookStatusFilter" class="text-xs border rounded px-2 py-1" @change="loadHooks">
            <option value="all">全部</option>
            <option value="open">open</option>
            <option value="resolved">resolved</option>
            <option value="overdue">overdue</option>
          </select>
          <button class="text-xs px-2 py-1 border rounded bg-white" :disabled="hooksLoading" @click="loadHooks">刷新列表</button>
        </div>
      </div>

      <p v-if="hooksLoading" class="text-xs text-gray-500">載入鉤子中…</p>
      <p v-else-if="!hooks.length" class="text-xs text-gray-400">目前無鉤子資料</p>
      <div v-else class="space-y-2 max-h-44 overflow-auto">
        <article v-for="hook in hooks" :key="hook.hook_id" class="border border-gray-200 rounded bg-white p-2 text-xs space-y-1">
          <div class="flex items-center justify-between gap-2">
            <span class="font-medium text-gray-700">{{ hook.hook_id }}</span>
            <span class="px-2 py-0.5 rounded" :class="statusClass(hook.status)">{{ hook.status }}</span>
          </div>
          <div class="text-gray-600">introduced={{ hook.introduced_chapter }} · expected={{ hook.expected_resolve_chapter }} · payoff={{ hook.payoff_type }}</div>
          <div class="text-gray-500">retention={{ hook.reader_retention_target }} · intensity={{ hook.intensity_score }}</div>
          <div class="flex items-center gap-2" v-if="hook.status !== 'resolved'">
            <button class="px-2 py-1 rounded border border-emerald-300 bg-emerald-50 text-emerald-700 disabled:opacity-50" :disabled="loading" @click="resolveHookItem(hook)">
              標記已解
            </button>
            <span class="text-[11px] text-gray-500">resolve_chapter={{ chapterId || hook.expected_resolve_chapter }}</span>
          </div>
        </article>
      </div>
    </div>

    <div v-if="error" class="text-sm text-red-600" data-testid="lisa-error">{{ error }}</div>

    <div v-if="result" class="border border-gray-200 rounded bg-gray-50 p-3 space-y-2" data-testid="lisa-result">
      <div class="text-xs text-gray-500">證據：{{ result.evidence_ref?.evidence_id || '-' }}</div>
      <div class="grid grid-cols-2 gap-2 text-xs text-gray-700">
        <div><span class="font-semibold">意圖：</span>{{ result.intent_label_zh }}</div>
        <div><span class="font-semibold">安全模式：</span>{{ safetyLabels[result.safety_mode] }}</div>
      </div>
      <div class="rounded border border-gray-200 bg-white p-2 text-xs text-gray-700">
        <div class="font-semibold text-gray-800">變更計畫</div>
        <div>plan_id: {{ result.mutation_plan_ref.plan_id }}</div>
        <div>mode: {{ result.mutation_plan_ref.mode }}</div>
        <div>writeback: {{ result.mutation_plan_ref.writeback }}</div>
        <div>requires_reviewer_verdict: {{ result.mutation_plan_ref.requires_reviewer_verdict }}</div>
      </div>
      <div class="rounded border border-gray-200 bg-white p-2 text-xs text-gray-700">
        <div class="font-semibold text-gray-800">回滾能力</div>
        <div>status: {{ result.rollbackability.status }}</div>
        <div>rollback_required: {{ result.rollbackability.rollback_required }}</div>
        <div v-if="result.rollbackability.snapshot_ref">snapshot_ref: {{ result.rollbackability.snapshot_ref }}</div>
      </div>
      <div>
        <div class="text-xs font-semibold text-gray-700">assistant_plan</div>
        <ul class="list-disc list-inside text-sm text-gray-700">
          <li v-for="step in result.assistant_plan" :key="step">{{ step }}</li>
        </ul>
      </div>
      <div>
        <div class="text-xs font-semibold text-gray-700">memory_reads</div>
        <ul class="list-disc list-inside text-xs text-gray-700">
          <li v-for="item in result.memory_reads" :key="item.scope + ':' + item.ref">
            {{ item.scope }} → {{ item.ref }}（{{ item.reason }}）
          </li>
        </ul>
      </div>
      <div v-if="result.risk_flags?.length">
        <div class="text-xs font-semibold text-amber-700">risk_flags</div>
        <ul class="list-disc list-inside text-xs text-amber-700">
          <li v-for="flag in result.risk_flags" :key="flag">{{ flag }}</li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import {
  buildOpenClawAssistantPlan,
  createHook,
  fetchHookStats,
  listHooks,
  resolveHook,
  type AssistantIntent,
  type HookChainRecord,
  type HookStatus,
  type OpenClawAssistantResponse,
  type SafetyMode,
} from '@/api/openclawAssistant'

const props = defineProps<{
  projectId: string
  chapterId?: string | null
}>()

const intentOptions = [
  { value: 'research', label: '研究勘查' },
  { value: 'outline', label: '大綱規劃' },
  { value: 'draft', label: '正文草擬' },
  { value: 'rewrite', label: '重寫修補' },
  { value: 'hook_repair', label: '鉤子修補' },
  { value: 'prompt_review', label: '提示詞審查' },
] as const

const safetyLabels: Record<SafetyMode, string> = {
  snapshot_only: '快照唯讀',
  execute_guarded: '受治理執行',
}

const intent = ref<AssistantIntent>('draft')
const safetyMode = ref<SafetyMode>('snapshot_only')
const chapterBrief = ref('')
const loading = ref(false)
const error = ref('')
const result = ref<OpenClawAssistantResponse | null>(null)
const stats = ref<Record<string, number> | null>(null)
const hooks = ref<HookChainRecord[]>([])
const hooksLoading = ref(false)
const hookStatusFilter = ref<'all' | HookStatus>('all')

const chapterId = computed(() => props.chapterId ?? null)
const selectedIntentLabel = computed(() => {
  return intentOptions.find(option => option.value === intent.value)?.label ?? intent.value
})

const statusClass = (status: HookStatus) => {
  if (status === 'resolved') return 'bg-emerald-100 text-emerald-700'
  if (status === 'overdue') return 'bg-rose-100 text-rose-700'
  return 'bg-amber-100 text-amber-700'
}

const runAssistant = async () => {
  if (!props.projectId?.trim()) {
    error.value = '請先填寫 Project ID'
    return
  }
  loading.value = true
  error.value = ''
  try {
    result.value = await buildOpenClawAssistantPlan({
      project_id: props.projectId,
      chapter_id: chapterId.value,
      intent: intent.value,
      payload_v3_ref: {
        scene_type: 'scene',
        input: chapterBrief.value,
      },
      constraints: {
        personal_mode: true,
      },
      safety_mode: safetyMode.value,
    })
  } catch (e: any) {
    error.value = e?.response?.data?.detail || e?.message || 'Lisa 助理請求失敗'
  } finally {
    loading.value = false
  }
}

const createHookFromDraft = async () => {
  if (!chapterId.value) {
    error.value = '缺少 chapterId，無法建立鉤子'
    return
  }
  loading.value = true
  error.value = ''
  try {
    await createHook(chapterId.value, {
      introduced_chapter: chapterId.value,
      intensity_score: 0.75,
      expected_resolve_chapter: chapterId.value,
      payoff_type: 'pending_reveal',
      reader_retention_target: 0.7,
      linked_scene_ids: [],
    })
    await reloadAll()
  } catch (e: any) {
    error.value = e?.response?.data?.detail || e?.message || '建立鉤子失敗'
  } finally {
    loading.value = false
  }
}

const resolveHookItem = async (hook: HookChainRecord) => {
  loading.value = true
  error.value = ''
  try {
    await resolveHook(hook.hook_id, {
      resolve_chapter: chapterId.value || hook.expected_resolve_chapter,
      payoff_type: hook.payoff_type,
    })
    await reloadAll()
  } catch (e: any) {
    error.value = e?.response?.data?.detail || e?.message || '更新鉤子狀態失敗'
  } finally {
    loading.value = false
  }
}

const loadHooks = async () => {
  hooksLoading.value = true
  try {
    hooks.value = await listHooks(hookStatusFilter.value === 'all' ? undefined : hookStatusFilter.value)
  } catch {
    hooks.value = []
  } finally {
    hooksLoading.value = false
  }
}

const reloadStats = async () => {
  try {
    stats.value = await fetchHookStats()
  } catch {
    // Non-blocking stats refresh.
  }
}

const reloadAll = async () => {
  await Promise.all([reloadStats(), loadHooks()])
}

onMounted(() => {
  void reloadAll()
})
</script>
