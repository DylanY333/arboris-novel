<template>
  <div class="p-6 sm:p-10 bg-slate-50 min-h-screen">
    <div class="max-w-5xl mx-auto space-y-6">
      <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 class="text-3xl font-bold text-slate-800">Resource Planner</h1>
          <p class="text-slate-500 mt-1">為指定專案/章節自動綁定角色、場景、道具與規則</p>
        </div>
        <router-link
          to="/workspace"
          class="inline-flex items-center text-sm px-4 py-2 rounded-lg border border-slate-200 bg-white text-slate-600 hover:text-slate-800 hover:border-slate-300 transition"
        >
          返回工作台
        </router-link>
      </div>

      <section class="bg-white rounded-2xl shadow-sm border border-slate-100 p-6 space-y-6">
        <div class="grid md:grid-cols-2 gap-4">
          <div>
            <label class="text-sm font-medium text-slate-600">專案 ID <span class="text-rose-500">*</span></label>
            <input
              v-model="projectId"
              type="text"
              class="w-full mt-1 rounded-lg border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400"
              placeholder="如：proj_123"
              required
            />
          </div>
          <div>
            <label class="text-sm font-medium text-slate-600">章節 ID（可選）</label>
            <input
              v-model="chapterId"
              type="text"
              class="w-full mt-1 rounded-lg border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400"
              placeholder="未選擇則生成全局計畫"
            />
          </div>
          <div>
            <label class="text-sm font-medium text-slate-600">章節標題</label>
            <input
              v-model="chapterTitle"
              type="text"
              class="w-full mt-1 rounded-lg border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400"
              placeholder="例如：第十章 銀光決戰"
            />
          </div>
          <div>
            <label class="text-sm font-medium text-slate-600">重點角色 ID（逗號分隔）</label>
            <input
              v-model="focusCharacters"
              type="text"
              class="w-full mt-1 rounded-lg border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400"
              placeholder="12,45,78"
            />
          </div>
          <div>
            <label class="text-sm font-medium text-slate-600">附帶素材 ID（逗號分隔，可選）</label>
            <input
              v-model="materialIds"
              type="text"
              class="w-full mt-1 rounded-lg border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400"
              placeholder="在素材庫挑選後填入，如：3,8"
            />
          </div>
        </div>
        <div>
          <label class="text-sm font-medium text-slate-600">章節概述 / 導演提示</label>
          <textarea
            v-model="outlineHint"
            rows="3"
            class="w-full mt-1 rounded-lg border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-slate-400"
            placeholder="描述本章節的節奏、場面或必須出現的象徵"
          />
        </div>
        <div class="flex flex-wrap gap-3">
          <button
            class="px-5 py-2 rounded-lg bg-slate-800 text-white text-sm font-semibold hover:bg-slate-900 transition disabled:opacity-60"
            :disabled="!projectId || loading"
            @click="handleGenerate"
          >
            {{ loading ? '生成中…' : '重新生成計畫' }}
          </button>
          <button
            class="px-5 py-2 rounded-lg border border-slate-300 text-slate-600 text-sm font-semibold hover:bg-slate-100 transition disabled:opacity-60"
            :disabled="!projectId || loading"
            @click="handleFetch"
          >
            只讀取現有計畫
          </button>
          <p v-if="error" class="text-sm text-rose-500">{{ error }}</p>
        </div>
      </section>

      <section v-if="plan" class="space-y-6">
        <div class="bg-white rounded-2xl shadow-sm border border-slate-100 p-6">
          <div class="flex flex-col md:flex-row md:items-center justify-between gap-4">
            <div>
              <p class="text-xs uppercase text-slate-400 tracking-wide">綁定結果</p>
              <h2 class="text-2xl font-semibold text-slate-800">{{ planHeader }}</h2>
              <p v-if="plan.notes" class="text-sm text-slate-500 mt-1">{{ plan.notes }}</p>
            </div>
            <div class="text-sm text-slate-500">
              更新於 {{ new Date(plan.updated_at).toLocaleString() }}
            </div>
          </div>
          <div v-if="plan.missing_categories.length" class="mt-4 rounded-xl border border-amber-200 bg-amber-50 p-4">
            <p class="font-medium text-amber-700 mb-2">缺口提醒</p>
            <ul class="text-sm text-amber-700 list-disc pl-5 space-y-1">
              <li v-for="bucket in plan.missing_categories" :key="bucket">尚未補齊 {{ bucket }}</li>
            </ul>
          </div>
          <div v-if="plan.resource_request" class="mt-4">
            <details class="rounded-xl border border-slate-200 bg-slate-50">
              <summary class="px-4 py-2 cursor-pointer text-sm font-semibold text-slate-700">缺口請求稿</summary>
              <pre class="p-4 text-sm text-slate-700 whitespace-pre-wrap">{{ plan.resource_request }}</pre>
            </details>
          </div>
        </div>

        <div class="grid lg:grid-cols-2 gap-6">
          <div
            v-for="section in sectionConfigs"
            :key="section.key"
            :class="['bg-white rounded-2xl border border-slate-100 shadow-sm p-5 space-y-4', section.fullWidth ? 'lg:col-span-2' : '']"
          >
            <div class="flex items-center justify-between">
              <div>
                <p class="text-xs uppercase tracking-wide text-slate-400">{{ section.badge }}</p>
                <h3 class="text-lg font-semibold text-slate-800">{{ section.title }}</h3>
              </div>
              <span :class="['text-sm font-semibold', section.color]">{{ section.items.length }}</span>
            </div>
            <div v-if="section.items.length" class="space-y-4">
              <article
                v-for="item in section.items"
                :key="`${section.key}-${item.title}-${item.resource_id ?? ''}`"
                class="p-4 rounded-xl border border-slate-100 bg-slate-50/70"
              >
                <div class="flex items-center justify-between gap-2">
                  <h4 class="font-semibold text-slate-800">{{ item.title }}</h4>
                  <span
                    v-if="item.subtitle"
                    class="text-xs px-2 py-0.5 rounded-full bg-white text-slate-500 border border-slate-200"
                  >
                    {{ item.subtitle }}
                  </span>
                </div>
                <p v-if="item.summary" class="text-sm text-slate-600 mt-2">{{ item.summary }}</p>
                <p v-if="item.evidence" class="text-xs text-slate-400 mt-1">證據：{{ item.evidence }}</p>
              </article>
            </div>
            <p v-else class="text-sm text-slate-400">尚無資料</p>
          </div>
        </div>

        <div
          v-if="plan?.toon_packet"
          class="bg-white rounded-2xl shadow-sm border border-slate-100 p-6 space-y-4"
        >
          <div class="flex flex-col md:flex-row md:items-center md:justify-between gap-3">
            <div>
              <p class="text-xs uppercase text-slate-400 tracking-wide">JSON → TOON 格式化</p>
              <h3 class="text-lg font-semibold text-slate-800">結構化資料包</h3>
              <p class="text-sm text-slate-500">
                自動轉為 TOON 格式提供 LLM 輸入，可在 ResourceBinder / Chat Assistant 直接引用。
              </p>
            </div>
            <div class="flex items-center gap-2">
              <button
                class="px-3 py-1.5 text-xs rounded-full border"
                :class="previewMode === 'toon' ? 'bg-indigo-600 text-white border-indigo-600' : 'text-slate-600 border-slate-200'"
                @click="previewMode = 'toon'"
              >
                TOON
              </button>
              <button
                class="px-3 py-1.5 text-xs rounded-full border"
                :class="previewMode === 'json' ? 'bg-slate-800 text-white border-slate-800' : 'text-slate-600 border-slate-200'"
                @click="previewMode = 'json'"
              >
                JSON
              </button>
            </div>
          </div>
          <div v-if="tokenStats" class="grid sm:grid-cols-4 gap-3 text-center text-sm">
            <div class="rounded-xl bg-slate-50 border border-slate-100 p-3">
              <p class="text-xs uppercase text-slate-400">JSON 長度</p>
              <p class="text-2xl font-semibold text-slate-900">{{ tokenStats.json_chars }}</p>
            </div>
            <div class="rounded-xl bg-slate-50 border border-slate-100 p-3">
              <p class="text-xs uppercase text-slate-400">TOON 長度</p>
              <p class="text-2xl font-semibold text-slate-900">{{ tokenStats.toon_chars }}</p>
            </div>
            <div class="rounded-xl bg-emerald-50 border border-emerald-100 p-3">
              <p class="text-xs uppercase text-emerald-600">節省字元</p>
              <p class="text-2xl font-semibold text-emerald-700">{{ tokenStats.delta_chars }}</p>
            </div>
            <div class="rounded-xl bg-emerald-50 border border-emerald-100 p-3">
              <p class="text-xs uppercase text-emerald-600">估計節省%</p>
              <p class="text-2xl font-semibold text-emerald-700">{{ tokenStats.delta_percent }}%</p>
            </div>
          </div>
          <pre class="rounded-xl bg-slate-900 text-slate-50 text-xs p-4 overflow-auto max-h-72 whitespace-pre-wrap">
{{ displayedPacket }}
          </pre>
        </div>
      </section>

      <section v-else class="text-center py-16 bg-white rounded-2xl border border-dashed border-slate-200">
        <p class="text-slate-500">尚未載入任何資源計畫。請輸入專案後點擊「重新生成」或「只讀取」。</p>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useResourcePlanStore } from '@/stores/resourcePlan'

const store = useResourcePlanStore()
const projectId = ref('')
const chapterId = ref('')
const chapterTitle = ref('')
const outlineHint = ref('')
const focusCharacters = ref('')
const materialIds = ref('')

const loading = computed(() => store.loading)
const plan = computed(() => store.currentPlan)
const planHeader = computed(() => {
  if (!plan.value) return ''
  return plan.value.chapter_id ? `章節計畫 #${plan.value.chapter_id}` : '全局計畫'
})
const error = computed(() => store.error)
const tokenStats = computed(() => plan.value?.token_stats)
const toonPacket = computed(() => plan.value?.toon_packet ?? '')
const planJsonSnapshot = computed(() => {
  if (!plan.value) return ''
  const payload = {
    cast: plan.value.cast,
    locations: plan.value.locations,
    props: plan.value.props,
    rules: plan.value.rules,
    quotes: plan.value.quotes,
  }
  return JSON.stringify(payload, null, 2)
})
const previewMode = ref<'toon' | 'json'>('toon')
const displayedPacket = computed(() => (previewMode.value === 'toon' ? toonPacket.value : planJsonSnapshot.value))
watch(plan, () => {
  previewMode.value = 'toon'
})

const parseNumber = (value: string): number | null => {
  const num = Number(value)
  return Number.isFinite(num) ? num : null
}

const parseNumberList = (value: string): number[] => {
  if (!value.trim()) return []
  return value
    .split(',')
    .map((item) => Number(item.trim()))
    .filter((val) => Number.isFinite(val))
}

const sectionConfigs = computed(() => {
  const current = plan.value
  return [
    { key: 'cast', title: 'Cast / 演員陣列', badge: '角色', color: 'text-rose-500', items: current?.cast ?? [] },
    { key: 'locations', title: 'Locations / 場景蒐羅', badge: '場景', color: 'text-blue-500', items: current?.locations ?? [] },
    { key: 'props', title: 'Props & Artifacts', badge: '道具', color: 'text-emerald-500', items: current?.props ?? [] },
    { key: 'rules', title: 'World Rules', badge: '規則', color: 'text-violet-500', items: current?.rules ?? [] },
    { key: 'quotes', title: 'Quotes & Beats', badge: '引用', color: 'text-amber-500', items: current?.quotes ?? [], fullWidth: true },
  ]
})

const handleFetch = async () => {
  if (!projectId.value) return
  await store.fetchPlan(projectId.value, parseNumber(chapterId.value))
}

const handleGenerate = async () => {
  if (!projectId.value) return
  await store.generatePlan({
    project_id: projectId.value,
    chapter_id: parseNumber(chapterId.value),
    chapter_title: chapterTitle.value || undefined,
    outline_hint: outlineHint.value || undefined,
    focus_characters: parseNumberList(focusCharacters.value),
    include_material_ids: parseNumberList(materialIds.value),
    force_refresh: true,
  })
}
</script>
