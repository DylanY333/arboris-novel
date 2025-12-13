<template>
  <div class="max-w-4xl mx-auto p-6 space-y-6">
    <section class="bg-white rounded-2xl shadow p-6 space-y-4">
      <header>
        <h2 class="text-2xl font-semibold text-slate-900">Chat Assistant</h2>
        <p class="text-sm text-slate-500">
          用自然語言下指令，支援 Token 成本查詢 / 評估摘要 / 資源計畫 / 批次任務狀態。
        </p>
      </header>

      <div class="grid gap-4 md:grid-cols-2">
        <div class="space-y-1">
          <label class="text-sm font-medium text-slate-600">Project (可選)</label>
          <select v-model="projectId" class="input">
            <option value="">不指定</option>
            <option v-for="project in novelStore.projects" :key="project.id" :value="project.id">
              {{ project.title }}
            </option>
          </select>
        </div>
        <div class="space-y-1">
          <label class="text-sm font-medium text-slate-600">Chapter ID (可選)</label>
          <input v-model.number="chapterId" type="number" class="input" placeholder="章節號碼" />
        </div>
      </div>

      <textarea
        v-model="message"
        rows="3"
        class="input"
        placeholder="例：查詢專案 token 成本、生成資源計畫或查看批次任務 #12 狀態"
      ></textarea>

      <div class="flex flex-wrap gap-2">
        <button
          v-for="suggestion in suggestions"
          :key="suggestion.label"
          class="px-3 py-1.5 rounded-full bg-slate-100 text-sm text-slate-600 hover:bg-slate-200"
          @click="applySuggestion(suggestion.message)"
        >
          {{ suggestion.label }}
        </button>
      </div>

      <div class="flex flex-wrap items-center gap-3">
        <button class="btn-primary" :disabled="chatStore.loading" @click="sendCommand">
          {{ chatStore.loading ? '執行中…' : '送出' }}
        </button>
        <button class="btn-outline" :disabled="!chatStore.history.length" @click="chatStore.clearHistory">
          清除紀錄
        </button>
        <button
          v-if="voiceSupported"
          class="btn-outline flex items-center gap-1"
          :class="{ 'bg-blue-50 border-blue-300 text-blue-700': listening }"
          @click="toggleVoice"
        >
          {{ listening ? '停止語音' : '語音輸入' }}
        </button>
        <label class="inline-flex items-center gap-2 text-sm text-slate-600">
          <input v-model="persistHistory" type="checkbox" class="rounded border-slate-300 text-blue-600 focus:ring-blue-500" />
          自動保存紀錄
        </label>
      </div>

      <div
        v-if="chatStore.error"
        class="flex items-start gap-2 rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700"
      >
        <span class="text-lg leading-none">⚠️</span>
        <span>{{ chatStore.error }}</span>
      </div>
      <div
        v-else-if="voiceSupported && listening"
        class="flex items-center gap-2 rounded-2xl border border-indigo-200 bg-indigo-50 px-4 py-2 text-sm text-indigo-700"
      >
        <span class="text-lg leading-none">🎙</span>
        <span>語音聽寫中…請清晰說話，完成後會自動填入文字。</span>
      </div>
      <div
        v-else-if="!voiceSupported"
        class="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-2 text-xs text-slate-500"
      >
        瀏覽器尚未支援語音輸入，建議使用 Chrome 或 Edge 最新版本。
      </div>
    </section>

    <section class="bg-white rounded-2xl shadow p-6 space-y-4">
      <header class="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 class="text-lg font-semibold text-slate-900">回應紀錄</h3>
          <p class="text-sm text-slate-500">最新在上方，可依意圖篩選。</p>
        </div>
        <div class="flex items-center gap-2">
          <label class="text-xs font-medium text-slate-500">意圖篩選</label>
          <select v-model="intentFilter" class="input h-9 min-w-[160px]">
            <option v-for="option in intentOptions" :key="option.value" :value="option.value">
              {{ option.label }}
            </option>
          </select>
        </div>
      </header>
      <div v-if="!displayedHistory.length" class="text-sm text-slate-500">
        {{ chatStore.history.length ? '該篩選條件暫無紀錄' : '尚無紀錄，輸入訊息後送出即可。' }}
      </div>
      <div
        v-for="(entry, index) in displayedHistory"
        :key="index"
        class="border border-slate-200 rounded-xl p-4 space-y-3"
      >
        <div class="flex items-center justify-between text-xs text-slate-500">
          <span :class="['px-2 py-0.5 rounded-full font-medium', badgeClass(entry.intent, entry.isError)]">
            {{ intentLabel(entry.intent) }}
          </span>
          <span>{{ formatTimestamp(entry.timestamp) }}</span>
        </div>
        <p class="text-slate-800">{{ entry.summary }}</p>
        <div
          v-if="entry.intent === 'evaluation_summary' && entry.payload?.evaluations?.length"
          class="text-xs text-slate-600 space-y-1"
        >
          <p class="font-medium text-slate-700">最近評估：</p>
          <div v-for="ev in entry.payload.evaluations.slice(0, 3)" :key="ev.chapter_id" class="flex justify-between">
            <span>第 {{ ev.chapter_number }} 章 · {{ ev.decision || 'pending' }}</span>
            <span>{{ ev.score ? Number(ev.score).toFixed?.(2) : '' }}</span>
          </div>
        </div>
        <div
          v-else-if="entry.intent === 'batch_status' && entry.payload?.items?.length"
          class="text-xs text-slate-600 space-y-1"
        >
          <p class="font-medium text-slate-700">批次最近項目：</p>
          <div v-for="item in entry.payload.items" :key="item.sequence_no || item.sequence" class="flex justify-between">
            <span>#{{ item.sequence_no || item.sequence }} · {{ item.filename }}</span>
            <span class="capitalize">{{ item.status }}</span>
          </div>
        </div>
        <div
          v-else-if="entry.intent === 'resource_plan' && entry.payload?.cast"
          class="text-xs text-slate-600 space-y-1"
        >
          <p class="font-medium text-slate-700">資源摘要：</p>
          <p>角色 {{ entry.payload.cast.length }} / 場景 {{ entry.payload.locations?.length || 0 }}</p>
        </div>
        <pre class="bg-slate-50 text-xs text-slate-600 p-3 rounded-lg overflow-x-auto">{{ formatPayload(entry.payload) }}</pre>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useChatAssistantStore } from '@/stores/chatAssistant'
import { useNovelStore } from '@/stores/novel'

const chatStore = useChatAssistantStore()
const novelStore = useNovelStore()
const route = useRoute()
const router = useRouter()
const projectId = ref('')
const chapterId = ref<number | null>(null)
const message = ref('')
const suggestions = [
  { label: '查詢 Token 成本', message: '查詢 token 成本' },
  { label: '查看評估摘要', message: '列出最近的評估摘要' },
  { label: '產生資源計畫', message: '幫我生成資源計畫' },
  { label: '顯示批次任務狀態', message: '查看批次任務狀態' },
]
const intentFilter = ref('all')
const intentOptions = [
  { value: 'all', label: '全部' },
  { value: 'token_summary', label: 'Token 成本' },
  { value: 'evaluation_summary', label: '評估摘要' },
  { value: 'resource_plan', label: '資源計畫' },
  { value: 'batch_status', label: '批次狀態' },
  { value: 'error', label: '錯誤' },
]

const persistHistory = chatStore.persistHistory
const voiceSupported = ref(false)
const listening = ref(false)

type SpeechRecognitionLike = {
  lang: string
  continuous: boolean
  interimResults: boolean
  maxAlternatives: number
  start: () => void
  stop: () => void
  onresult: ((event: any) => void) | null
  onerror: ((event: any) => void) | null
  onend: (() => void) | null
}

type SpeechRecognitionConstructor = new () => SpeechRecognitionLike

let recognition: SpeechRecognitionLike | null = null

const displayedHistory = computed(() => {
  if (intentFilter.value === 'all') return chatStore.history
  return chatStore.history.filter((entry) => entry.intent === intentFilter.value)
})

const sendCommand = async () => {
  if (!message.value.trim()) return
  await chatStore.execute({
    project_id: projectId.value || undefined,
    chapter_id: chapterId.value || undefined,
    message: message.value.trim(),
  })
  message.value = ''
}

const applySuggestion = (text: string) => {
  message.value = text
}

const toggleVoice = () => {
  if (!recognition) return
  if (listening.value) {
    recognition.stop()
  } else {
    recognition.start()
  }
  listening.value = !listening.value
}

const setupVoice = () => {
  const SpeechRecognition =
    (window as unknown as { webkitSpeechRecognition?: SpeechRecognitionConstructor }).webkitSpeechRecognition ||
    (window as unknown as { SpeechRecognition?: SpeechRecognitionConstructor }).SpeechRecognition
  if (!SpeechRecognition) {
    voiceSupported.value = false
    return
  }
  voiceSupported.value = true
  recognition = new SpeechRecognition()
  recognition.lang = 'zh-TW'
  recognition.continuous = false
  recognition.interimResults = false
  recognition.maxAlternatives = 1
  recognition.onresult = (event) => {
    const transcript = event.results?.[0]?.[0]?.transcript
    if (transcript) {
      message.value = transcript
    }
    listening.value = false
  }
  recognition.onerror = () => {
    listening.value = false
  }
  recognition.onend = () => {
    listening.value = false
  }
}

const formatTimestamp = (value: string) => {
  const date = new Date(value)
  return date.toLocaleString()
}

const formatPayload = (payload: Record<string, unknown>) => {
  try {
    return JSON.stringify(payload, null, 2)
  } catch {
    return String(payload)
  }
}

const intentLabel = (intent: string) => {
  const mapping: Record<string, string> = {
    token_summary: 'Token 成本',
    evaluation_summary: '評估摘要',
    resource_plan: '資源計畫',
    batch_status: '批次狀態',
    error: '錯誤',
  }
  return mapping[intent] || intent
}

const badgeClass = (intent: string, isError?: boolean) => {
  if (isError || intent === 'error') {
    return 'bg-rose-100 text-rose-700 border border-rose-200'
  }
  const mapping: Record<string, string> = {
    token_summary: 'bg-emerald-100 text-emerald-700 border border-emerald-200',
    evaluation_summary: 'bg-indigo-100 text-indigo-700 border border-indigo-200',
    resource_plan: 'bg-amber-100 text-amber-700 border border-amber-200',
    batch_status: 'bg-sky-100 text-sky-700 border border-sky-200',
  }
  return mapping[intent] || 'bg-slate-100 text-slate-700 border border-slate-200'
}

const applyRoutePrefill = () => {
  if (typeof route.query.project_id === 'string') {
    projectId.value = route.query.project_id
  }
  if (typeof route.query.chapter_id === 'string') {
    const parsed = Number(route.query.chapter_id)
    chapterId.value = Number.isNaN(parsed) ? null : parsed
  }
  if (typeof route.query.message === 'string' && route.query.message.trim()) {
    message.value = route.query.message
  }
}

watch(
  () => route.fullPath,
  () => applyRoutePrefill(),
)

onMounted(async () => {
  applyRoutePrefill()
  if (!novelStore.projects.length) {
    try {
      await novelStore.loadProjects()
    } catch {
      // ignore load errors
    }
  }
  setupVoice()
})

onBeforeUnmount(() => {
  if (recognition && listening.value) {
    recognition.stop()
  }
})
</script>
