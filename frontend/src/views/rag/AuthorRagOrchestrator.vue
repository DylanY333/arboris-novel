<template>
  <div class="min-h-screen bg-slate-50 p-6 space-y-6">
    <section class="rounded-2xl bg-gradient-to-r from-slate-900 via-slate-800 to-amber-600 text-white p-6 shadow-lg">
      <div class="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
        <div class="space-y-2">
          <p class="text-sm uppercase tracking-[0.2em] text-amber-200 font-semibold">Author RAG Orchestrator</p>
          <h1 class="text-3xl font-bold leading-tight">場景驅動取材器 · NS-RAG-013</h1>
          <p class="text-sm text-slate-100 max-w-3xl">
            輸入場景 Brief、角色焦點與世界標籤，系統會規劃 2-3 條 RAG 檢索線，融合結果並分組呈現 mainstream /
            alternative 走向與使用提示。
          </p>
        </div>
        <div class="flex items-center gap-3">
          <div class="rounded-xl bg-white/10 px-4 py-3 backdrop-blur-sm border border-white/10 shadow">
            <p class="text-xs text-amber-100">Hybrid search · RAG v2.x</p>
            <p class="text-lg font-semibold">{{ result ? result.raw_hits.length : 0 }} hits curated</p>
          </div>
          <button
            class="px-4 py-3 rounded-xl bg-white text-slate-900 text-sm font-semibold shadow hover:-translate-y-0.5 transition"
            @click="applyPreset"
          >
            注入示例場景
          </button>
        </div>
      </div>
    </section>

    <section class="grid grid-cols-1 xl:grid-cols-3 gap-5">
      <div class="xl:col-span-2 bg-white rounded-2xl shadow border border-slate-200 p-5 space-y-4">
        <div class="flex items-center justify-between">
          <h2 class="text-lg font-semibold text-slate-900">場景描述</h2>
          <span class="text-xs text-slate-500">必填 project_id · 其他欄位越完整越精準</span>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <label class="flex flex-col gap-1 text-sm">
            <span class="text-slate-700 font-medium">Project ID</span>
            <input
              v-model="form.projectId"
              type="text"
              class="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 outline-none"
              placeholder="default / demo-project"
            />
          </label>
          <label class="flex flex-col gap-1 text-sm">
            <span class="text-slate-700 font-medium">Novel ID（可選）</span>
            <input
              v-model="form.novelId"
              type="text"
              class="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 outline-none"
              placeholder="novel-uuid"
            />
          </label>
          <label class="flex flex-col gap-1 text-sm">
            <span class="text-slate-700 font-medium">Chapter ID（可選）</span>
            <input
              v-model="form.chapterId"
              type="text"
              class="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 outline-none"
              placeholder="chapter-id"
            />
          </label>
          <div class="grid grid-cols-2 gap-3">
            <label class="flex flex-col gap-1 text-sm">
              <span class="text-slate-700 font-medium">Scene Type</span>
              <select
                v-model="form.sceneType"
                class="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 outline-none"
              >
                <option value="">自由填寫</option>
                <option v-for="option in sceneTypes" :key="option" :value="option">{{ option }}</option>
              </select>
            </label>
            <label class="flex flex-col gap-1 text-sm">
              <span class="text-slate-700 font-medium">Tone</span>
              <select
                v-model="form.tone"
                class="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 outline-none"
              >
                <option value="">未指定</option>
                <option v-for="option in tones" :key="option" :value="option">{{ option }}</option>
              </select>
            </label>
          </div>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <label class="flex flex-col gap-1 text-sm">
            <span class="text-slate-700 font-medium">Outline Brief / Beat</span>
            <textarea
              v-model="form.outline"
              rows="4"
              class="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 outline-none"
              placeholder="短句描述這個場景的衝突、目標、要素。"
            />
          </label>
          <div class="grid grid-rows-2 gap-3">
            <label class="flex flex-col gap-1 text-sm">
              <span class="text-slate-700 font-medium">Focus Characters（逗號分隔）</span>
              <input
                v-model="form.focusCharactersInput"
                type="text"
                class="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 outline-none"
                placeholder="林達, 江月, 老闆"
              />
            </label>
            <label class="flex flex-col gap-1 text-sm">
              <span class="text-slate-700 font-medium">World Tags / Motifs</span>
              <input
                v-model="form.worldTagsInput"
                type="text"
                class="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 outline-none"
                placeholder="賽博港口, 失控 AI, 家族密謀"
              />
            </label>
          </div>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
          <label class="flex flex-col gap-1 text-sm">
            <span class="text-slate-700 font-medium">Stakes (1-5)</span>
            <input
              v-model.number="form.stakes"
              type="number"
              min="1"
              max="5"
              class="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 outline-none"
            />
          </label>
          <label class="flex flex-col gap-1 text-sm">
            <span class="text-slate-700 font-medium">Per Query Top K</span>
            <input
              v-model.number="form.perQueryTopK"
              type="number"
              min="4"
              class="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 outline-none"
            />
          </label>
          <label class="flex flex-col gap-1 text-sm">
            <span class="text-slate-700 font-medium">Max Results (merged)</span>
            <input
              v-model.number="form.maxResults"
              type="number"
              min="4"
              class="rounded-lg border border-slate-300 px-3 py-2 text-sm focus:ring-2 focus:ring-amber-400 outline-none"
            />
          </label>
        </div>
        <div class="flex items-center justify-between gap-3 pt-2">
          <div class="text-xs text-slate-500">
            Hybrid min score：
            <input
              v-model.number="form.minScore"
              type="number"
              min="0"
              max="1"
              step="0.01"
              class="w-20 rounded-md border border-slate-300 px-2 py-1 text-xs focus:ring-2 focus:ring-amber-400 outline-none"
            />
          </div>
          <div class="flex items-center gap-3">
            <span v-if="error" class="text-xs text-red-500">{{ error }}</span>
            <button
              class="px-4 py-2 rounded-lg bg-slate-900 text-white text-sm font-semibold shadow hover:-translate-y-0.5 transition disabled:opacity-60"
              :disabled="loading"
              @click="runOrchestration"
            >
              {{ loading ? '執行中...' : '生成 RAG 檢索包' }}
            </button>
          </div>
        </div>
      </div>

      <div class="bg-white rounded-2xl shadow border border-slate-200 p-5 space-y-3">
        <div class="flex items-center justify-between">
          <h3 class="text-lg font-semibold text-slate-900">規劃概要</h3>
          <span class="text-xs text-slate-500">{{ queryPlan.length }} queries</span>
        </div>
        <div v-if="queryPlan.length" class="space-y-3">
          <article
            v-for="(plan, idx) in queryPlan"
            :key="`${plan.label}-${idx}`"
            class="rounded-xl border border-slate-200 px-3 py-3 bg-gradient-to-r from-white via-slate-50 to-amber-50"
          >
            <div class="flex items-center justify-between">
              <div class="flex items-center gap-2">
                <span class="h-2 w-2 rounded-full" :class="idx === 0 ? 'bg-amber-500' : 'bg-slate-400'"></span>
                <p class="text-sm font-semibold text-slate-800">{{ plan.label }}</p>
              </div>
              <span class="text-[11px] text-slate-500">top_k: {{ plan.top_k ?? plan.topK }}</span>
            </div>
            <p class="text-sm text-slate-700 mt-1">{{ plan.query }}</p>
            <p v-if="plan.focus" class="text-[11px] text-slate-500 mt-1">focus: {{ formatFocus(plan.focus) }}</p>
          </article>
        </div>
        <p v-else class="text-sm text-slate-500">執行後會顯示 Query 規劃與描述。</p>
      </div>
    </section>

    <section v-if="result" class="space-y-4">
      <div class="flex items-center justify-between">
        <div>
          <h3 class="text-xl font-semibold text-slate-900">分組提案 · {{ result.groups.length }} 組</h3>
          <p class="text-sm text-slate-500">每組為場景可用的模式，包含使用提示。</p>
        </div>
        <div class="text-xs text-slate-500">
          merged hits {{ result.raw_hits.length }} · project {{ result.project_id }}
          <span v-if="result.chapter_id"> · chapter {{ result.chapter_id }}</span>
        </div>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
        <article
          v-for="group in result.groups"
          :key="group.id"
          class="rounded-2xl border border-slate-200 bg-white shadow-sm overflow-hidden hover:-translate-y-0.5 transition"
        >
          <div class="px-4 py-3 bg-slate-900 text-white flex items-center justify-between">
            <div>
              <p class="text-sm uppercase tracking-wide text-amber-300 font-semibold">{{ group.label }}</p>
              <p class="text-xs text-slate-100">{{ group.description || '—' }}</p>
            </div>
            <span class="text-sm font-semibold">{{ group.hits.length }} hits</span>
          </div>
          <div class="p-4 space-y-2">
            <p v-if="group.suggested_usage" class="text-xs text-amber-700 bg-amber-50 border border-amber-100 rounded-lg px-3 py-2">
              {{ group.suggested_usage }}
            </p>
            <div class="space-y-2 max-h-56 overflow-y-auto pr-1">
              <div
                v-for="hit in group.hits"
                :key="hitKey(hit)"
                class="rounded-lg border border-slate-200 px-3 py-2 bg-slate-50"
              >
                <div class="flex items-center justify-between text-[11px] text-slate-500">
                  <span class="font-semibold text-slate-700">{{ hit.doc_id }}</span>
                  <span class="text-[10px]">
                    hybrid {{ formatScore(hit.hybrid_score) }} / vec {{ formatScore(hit.vector_score) }}
                  </span>
                </div>
                <p class="text-xs text-slate-700 mt-1 leading-snug line-clamp-3">{{ hit.content }}</p>
                <p v-if="tagsForHit(hit).length" class="text-[11px] text-amber-700 mt-1">
                  tags: {{ tagsForHit(hit).join('、') }}
                </p>
              </div>
            </div>
          </div>
        </article>
      </div>
    </section>

    <section v-if="result" class="bg-white rounded-2xl shadow border border-slate-200 p-5 space-y-3">
      <div class="flex items-center justify-between">
        <h3 class="text-lg font-semibold text-slate-900">Raw Hits（合併去重後）</h3>
        <span class="text-xs text-slate-500">{{ result.raw_hits.length }} rows</span>
      </div>
      <div class="overflow-x-auto">
        <table class="min-w-full text-sm">
          <thead class="bg-slate-100 text-slate-700">
            <tr>
              <th class="px-3 py-2 text-left font-medium">doc</th>
              <th class="px-3 py-2 text-left font-medium">chunk</th>
              <th class="px-3 py-2 text-left font-medium">hybrid</th>
              <th class="px-3 py-2 text-left font-medium">vector</th>
              <th class="px-3 py-2 text-left font-medium">keyword</th>
              <th class="px-3 py-2 text-left font-medium">source</th>
              <th class="px-3 py-2 text-left font-medium">snippet</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="hit in result.raw_hits"
              :key="hitKey(hit)"
              class="border-b last:border-0 hover:bg-amber-50"
            >
              <td class="px-3 py-2 text-xs text-slate-800">{{ hit.doc_id }}</td>
              <td class="px-3 py-2 text-xs text-slate-600">{{ hit.chunk_index ?? hit.chunk_id ?? '—' }}</td>
              <td class="px-3 py-2 text-xs text-slate-800 font-semibold">{{ formatScore(hit.hybrid_score) }}</td>
              <td class="px-3 py-2 text-xs text-slate-600">{{ formatScore(hit.vector_score) }}</td>
              <td class="px-3 py-2 text-xs text-slate-600">{{ formatScore(hit.keyword_score) }}</td>
              <td class="px-3 py-2 text-[11px] text-slate-500">{{ hit.source_query_label || '—' }}</td>
              <td class="px-3 py-2 text-xs text-slate-700 max-w-xl truncate">{{ hit.content }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import {
  runAuthorSceneOrchestrator,
  type AuthorSceneRequest,
  type AuthorSceneRagResult,
  type AuthorRagHit,
  type SceneType,
  type AuthorSceneTone,
} from '@/api/ragAuthor'

type QueryPlan = {
  label?: string
  query?: string
  top_k?: number
  focus?: Record<string, unknown>
  [key: string]: unknown
}

const loading = ref(false)
const error = ref<string | null>(null)
const result = ref<AuthorSceneRagResult | null>(null)

const sceneTypes: SceneType[] = [
  'intro',
  'confrontation',
  'reversal',
  'confession',
  'workplace_humiliation',
  'courtroom_battle',
  'family_conflict',
  'heist',
  'reunion',
  'trial',
  'resolution',
]

const tones: AuthorSceneTone[] = ['light', 'serious', 'dark', 'comic', 'high_drama', 'tender', 'cynical']

const form = reactive({
  projectId: 'default',
  novelId: '',
  chapterId: '',
  sceneType: 'confrontation' as SceneType | '',
  tone: 'serious' as AuthorSceneTone | '',
  stakes: 3,
  outline: '',
  focusCharactersInput: '',
  worldTagsInput: '',
  perQueryTopK: 12,
  maxResults: 18,
  minScore: 0,
})

const queryPlan = computed<QueryPlan[]>(() => result.value?.query_plan ?? [])

const parseList = (value: string): string[] =>
  value
    .split(/[\n,]/)
    .map(item => item.trim())
    .filter(item => item.length > 0)

const runOrchestration = async () => {
  if (!form.projectId.trim()) {
    error.value = 'Project ID 為必填'
    return
  }
  loading.value = true
  error.value = null
  const payload: AuthorSceneRequest = {
    project_id: form.projectId.trim(),
    novel_id: form.novelId.trim() || undefined,
    chapter_id: form.chapterId.trim() || undefined,
    scene_type: form.sceneType || undefined,
    tone: form.tone || undefined,
    stakes_level: form.stakes || undefined,
    outline_node_brief: form.outline || undefined,
    focus_characters: parseList(form.focusCharactersInput),
    world_tags: parseList(form.worldTagsInput),
    per_query_top_k: form.perQueryTopK,
    max_results: form.maxResults,
    min_score: form.minScore,
  }
  try {
    result.value = await runAuthorSceneOrchestrator(payload)
  } catch (err: unknown) {
    console.error(err)
    error.value = err instanceof Error ? err.message : 'Orchestrator 呼叫失敗，請稍後再試'
  } finally {
    loading.value = false
  }
}

const applyPreset = () => {
  form.projectId = 'demo'
  form.novelId = 'urban-prototype'
  form.chapterId = 'ch-12'
  form.sceneType = 'confrontation'
  form.tone = 'high_drama'
  form.stakes = 4
  form.outline = '夜半碼頭對峙：女主與走私團隊交涉，警察突然現身，揭露夥伴的雙面身份。'
  form.focusCharactersInput = '蘇晚, 安澤, 黑鯊'
  form.worldTagsInput = '霧港, 地下交易, 臥底'
}

const formatScore = (score?: number | null): string => (score ?? 0).toFixed(4)
const hitKey = (hit: AuthorRagHit): string => `${hit.doc_id}-${hit.chunk_id ?? 'na'}`
const tagsForHit = (hit: AuthorRagHit): string[] => {
  const tagsValue = hit.metadata ? (hit.metadata as Record<string, unknown>).tags : undefined
  return Array.isArray(tagsValue) ? tagsValue.map(tag => String(tag)) : []
}
const formatFocus = (focus?: Record<string, unknown>) => {
  if (!focus) return '—'
  return Object.entries(focus)
    .filter(([, v]) => v !== undefined && v !== null && String(v).length > 0)
    .map(([k, v]) => `${k}: ${Array.isArray(v) ? v.join('/') : v}`)
    .join(' · ')
}
</script>
