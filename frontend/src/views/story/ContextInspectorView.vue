<template>
  <div class="px-5 py-6 space-y-5">
    <section class="rounded-2xl bg-gradient-to-r from-amber-400 via-orange-400 to-emerald-500 px-5 py-4 shadow-lg text-white">
      <div class="flex flex-col gap-1 md:flex-row md:items-center md:justify-between">
        <div>
          <p class="text-sm font-semibold uppercase tracking-wide">StoryEngine · Debug Tooling</p>
          <h1 class="text-3xl font-bold leading-tight">Context Inspector</h1>
          <p class="text-sm text-emerald-50/90">
            快速檢視 merged_context / RAG / CITAF 信號，確認故事上下文是否健康。
          </p>
        </div>
        <div class="rounded-full bg-white/20 px-4 py-2 text-sm font-semibold shadow">
          Payload v2 Compatible
        </div>
      </div>
    </section>

    <div class="grid gap-4 md:grid-cols-2">
      <section class="rounded-xl border border-slate-200 bg-white px-4 py-3 shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <h2 class="text-lg font-semibold text-slate-900">依章節拉取</h2>
            <p class="text-sm text-slate-600">輸入章節資訊，後端會自動組裝世界書 / RAG / merged_context。</p>
          </div>
          <button class="primary-btn" :disabled="loading" @click="loadChapterContext">拉取</button>
        </div>
        <div class="mt-3 grid gap-2">
          <div class="grid grid-cols-1 gap-2 md:grid-cols-2">
            <label class="form-label">
              <span>Project ID</span>
              <input v-model="chapterForm.project_id" class="form-input" placeholder="project id" />
            </label>
            <label class="form-label">
              <span>Novel ID</span>
              <input v-model="chapterForm.novel_id" class="form-input" placeholder="optional" />
            </label>
          </div>
          <div class="grid grid-cols-1 gap-2 md:grid-cols-2">
            <label class="form-label">
              <span>Chapter ID</span>
              <input v-model="chapterForm.chapter_id" class="form-input" placeholder="optional" />
            </label>
            <label class="form-label">
              <span>Outline Node ID</span>
              <input v-model="chapterForm.outline_node_id" class="form-input" placeholder="optional" />
            </label>
          </div>
          <label class="form-label">
            <span>Chapter Brief</span>
            <textarea
              v-model="chapterForm.chapter_brief"
              class="form-textarea"
              rows="2"
              placeholder="用來檢索 RAG，並產生故事上下文"
            />
          </label>
          <div class="grid grid-cols-1 gap-2 md:grid-cols-2">
            <label class="form-label">
              <span>Target Lang</span>
              <input v-model="chapterForm.target_lang" class="form-input" />
            </label>
            <label class="form-label">
              <span>RAG Top K</span>
              <input v-model.number="chapterForm.rag_top_k" type="number" min="1" class="form-input" />
            </label>
          </div>
          <label class="inline-flex items-center gap-2 text-sm text-slate-700">
            <input v-model="chapterForm.use_rag" type="checkbox" class="form-checkbox" />
            啟用 RAG（使用 chapter_brief 搜索）
          </label>
        </div>
      </section>

      <section class="rounded-xl border border-slate-200 bg-white px-4 py-3 shadow-sm">
        <div class="flex items-center justify-between">
          <div>
            <h2 class="text-lg font-semibold text-slate-900">貼上原始上下文</h2>
            <p class="text-sm text-slate-600">直接貼 merged_context JSON / RAG snippets，跳過查詢。</p>
          </div>
          <button class="secondary-btn" :disabled="loading" @click="loadRawContext">解析</button>
        </div>
        <div class="mt-3 grid gap-2">
          <div class="grid grid-cols-1 gap-2 md:grid-cols-2">
            <label class="form-label">
              <span>Project ID</span>
              <input v-model="rawForm.project_id" class="form-input" placeholder="project id" />
            </label>
            <label class="form-label">
              <span>Novel ID</span>
              <input v-model="rawForm.novel_id" class="form-input" placeholder="optional" />
            </label>
          </div>
          <label class="form-label">
            <span>Merged Context JSON</span>
            <textarea
              v-model="rawForm.merged_context"
              class="form-textarea"
              rows="4"
              placeholder="貼上 merged_context JSON；空白則使用世界書 + RAG 重組"
            />
          </label>
          <label class="form-label">
            <span>RAG snippets JSON</span>
            <textarea
              v-model="rawForm.rag_snippets"
              class="form-textarea"
              rows="3"
              placeholder='[{"doc_id": "...", "content": "..."}]'
            />
          </label>
          <label class="form-label">
            <span>Merged Context Text</span>
            <textarea
              v-model="rawForm.merged_context_text"
              class="form-textarea"
              rows="2"
              placeholder="legacy merged_context_text（可選）"
            />
          </label>
          <p v-if="parseError" class="text-sm text-rose-600">{{ parseError }}</p>
        </div>
      </section>
    </div>

    <section class="rounded-xl border border-slate-200 bg-white px-4 py-3 shadow-sm">
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h3 class="text-lg font-semibold text-slate-900">上下文瀏覽</h3>
          <p class="text-sm text-slate-600">
            Characters / Worldbook / CITAF / RAG / merged_context / merged_context_text / Payload Diff
          </p>
        </div>
        <div class="flex flex-wrap gap-2">
          <button
            v-for="tab in tabs"
            :key="tab"
            class="tab-btn"
            :class="currentTab === tab ? 'tab-btn-active' : ''"
            :disabled="!hasData && tab !== 'Payload Diff'"
            @click="currentTab = tab"
          >
            {{ tab }}
          </button>
        </div>
      </div>

      <div v-if="loading" class="info info-loading mt-3">載入中…</div>
      <div v-else-if="error" class="info info-error mt-3">{{ error }}</div>

      <div class="mt-4 space-y-3">
        <div v-if="currentTab === 'Payload Diff'">
          <PayloadDiffPanel />
        </div>

        <div v-else-if="!response" class="hint text-sm">尚未載入資料，輸入章節或貼上原始上下文。</div>

        <div v-else class="space-y-3">
          <div v-show="currentTab === 'Characters'" class="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
            <article
              v-for="char in characterBlocks"
              :key="char.id"
              class="rounded-lg border border-slate-200 bg-slate-50 px-3 py-3 shadow-inner"
            >
              <div class="flex items-center justify-between">
                <div>
                  <p class="text-sm font-semibold text-slate-900">{{ char.name }}</p>
                  <p class="text-xs text-slate-600">
                    {{ char.role || '—' }}
                    <span v-if="char.tags?.length"> · {{ char.tags.join('、') }}</span>
                  </p>
                </div>
                <span v-if="char.importance !== undefined && char.importance !== null" class="text-[11px] text-amber-700">
                  importance: {{ char.importance }}
                </span>
              </div>
              <p v-if="char.profile_summary" class="mt-2 text-xs text-slate-700">
                {{ char.profile_summary }}
              </p>
              <p v-if="char.citaf_signals" class="mt-1 text-[11px] text-emerald-700">
                CITAF: {{ prettyJson(char.citaf_signals) }}
              </p>
            </article>
            <p v-if="!characterBlocks.length" class="text-sm text-slate-500">無角色上下文</p>
          </div>

        <div v-show="currentTab === 'Worldbook'" class="space-y-2">
          <div
            v-for="(items, type) in worldbookGrouped"
            :key="type"
            class="rounded-lg border border-slate-200 bg-slate-50 px-3 py-2"
          >
            <p class="text-sm font-semibold text-slate-800">
              {{ type }} · {{ items.length }}
            </p>
            <ul class="mt-1 space-y-1 text-[13px] text-slate-700">
              <li v-for="item in items" :key="item.id" class="flex flex-col">
                <span class="font-semibold">{{ item.name }}</span>
                <span v-if="item.summary" class="text-slate-600">{{ item.summary }}</span>
                <span v-if="item.tags?.length" class="text-xs text-slate-500">{{ item.tags.join('、') }}</span>
              </li>
            </ul>
          </div>
          <p v-if="!worldbookBlocks.length" class="text-sm text-slate-500">無世界書上下文</p>
        </div>

        <div v-show="currentTab === 'CITAF'" class="space-y-2">
          <article
            v-for="char in citafCharacters"
            :key="char.id"
            class="rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 shadow-inner"
          >
            <p class="text-sm font-semibold text-emerald-900">{{ char.name }}</p>
            <div class="mt-1 grid grid-cols-1 gap-1 md:grid-cols-2">
              <div v-for="(signals, key) in char.citaf_signals" :key="key" class="rounded border border-emerald-100 bg-white px-2 py-1">
                <p class="text-[11px] font-semibold text-emerald-700 uppercase">{{ key }}</p>
                <ul class="list-disc list-inside text-[12px] text-emerald-800">
                  <li v-for="(signal, idx) in signals" :key="`${key}-${idx}`">{{ signal }}</li>
                </ul>
              </div>
            </div>
          </article>
          <p v-if="!citafCharacters.length" class="text-sm text-slate-500">無 CITAF 信號</p>
        </div>

        <div v-show="currentTab === 'RAG'" class="grid gap-3 lg:grid-cols-2">
          <article
            v-for="snip in ragBlocks"
            :key="`${snip.doc_id}-${snip.chunk_id || '0'}`"
            class="rounded-lg border border-slate-200 bg-slate-50 px-3 py-2"
          >
            <div class="flex items-center justify-between">
              <p class="text-sm font-semibold text-slate-900">{{ snip.doc_id }}</p>
              <span class="text-[11px] text-slate-600">chunk: {{ snip.chunk_id || '—' }}</span>
            </div>
            <p class="text-[12px] text-slate-600">
              hybrid: {{ formatScore(snip.hybrid_score) }} · vector: {{ formatScore(snip.vector_score) }} · keyword:
              {{ formatScore(snip.keyword_score) }}
            </p>
            <p class="mt-1 text-[13px] text-slate-800">
              {{ truncateContent(snip.content) }}
            </p>
          </article>
          <p v-if="!ragBlocks.length" class="text-sm text-slate-500">無 RAG blocks</p>

          <div class="lg:col-span-2">
            <p class="text-sm font-semibold text-slate-900">Raw Snippets (StoryEngineRagSnippet)</p>
            <div class="grid gap-2 md:grid-cols-2">
              <article
                v-for="snip in ragSnippets"
                :key="`${snip.doc_id}-${snip.chunk_id || 'raw'}`"
                class="rounded border border-slate-200 bg-white px-3 py-2"
              >
                <p class="text-xs text-slate-600">
                  {{ snip.doc_id }} / {{ snip.chunk_id || '—' }}
                </p>
                <p class="text-[13px] text-slate-800">{{ truncateContent(snip.content) }}</p>
              </article>
            </div>
            <p v-if="!ragSnippets.length" class="text-sm text-slate-500">尚無原始 snippets</p>
          </div>
        </div>

        <div v-show="currentTab === 'merged_context'">
          <div class="rounded-lg border border-slate-200 bg-slate-50 px-3 py-2">
            <p class="text-sm font-semibold text-slate-900">merged_context JSON</p>
            <pre class="mt-2 overflow-auto text-[12px] leading-relaxed text-slate-800">{{ prettyJson(mergedContext) }}</pre>
          </div>
        </div>

        <div v-show="currentTab === 'merged_context_text'">
          <div class="rounded-lg border border-slate-200 bg-slate-50 px-3 py-2">
            <p class="text-sm font-semibold text-slate-900">merged_context_text</p>
            <pre class="mt-2 whitespace-pre-wrap text-[13px] leading-relaxed text-slate-800">
{{ mergedContextText || '—' }}
            </pre>
          </div>
        </div>
      </div>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import type { CharacterContextBlock, MergedContext, StoryEngineRagSnippet, WorldbookContextBlock } from '@/api/story'
import PayloadDiffPanel from '@/components/inspector/PayloadDiffPanel.vue'
import { useStoryContextInspectorStore } from '@/stores/storyContextInspectorStore'

const store = useStoryContextInspectorStore()
const chapterForm = reactive({
  project_id: 'demo-project',
  novel_id: '',
  chapter_id: '',
  outline_node_id: '',
  chapter_brief: '',
  target_lang: 'zh-CN',
  use_rag: true,
  rag_top_k: 5,
})
const rawForm = reactive({
  project_id: 'demo-project',
  novel_id: '',
  chapter_id: '',
  merged_context: '',
  rag_snippets: '',
  merged_context_text: '',
})
const parseError = ref<string | null>(null)

const tabs = ['Characters', 'Worldbook', 'CITAF', 'RAG', 'merged_context', 'merged_context_text', 'Payload Diff'] as const
const currentTab = ref<(typeof tabs)[number]>('Characters')

const response = computed(() => store.data)
const loading = computed(() => store.loading)
const error = computed(() => store.error)
const hasData = computed(() => !!response.value)
const characterBlocks = computed<CharacterContextBlock[]>(() => response.value?.characters ?? [])
const worldbookBlocks = computed<WorldbookContextBlock[]>(() => response.value?.worldbook ?? [])
const worldbookGrouped = computed<Record<string, WorldbookContextBlock[]>>(() => {
  const groups: Record<string, WorldbookContextBlock[]> = {}
  worldbookBlocks.value.forEach(block => {
    const key = block.entity_type || 'unknown'
    if (!groups[key]) groups[key] = []
    groups[key].push(block)
  })
  return groups
})
const ragBlocks = computed(() => response.value?.rag ?? [])
const ragSnippets = computed<StoryEngineRagSnippet[]>(() => response.value?.rag_snippets ?? [])
const mergedContext = computed<MergedContext | null>(() => response.value?.merged_context ?? null)
const mergedContextText = computed(() => response.value?.merged_context_text ?? '')
const citafCharacters = computed(() => characterBlocks.value.filter(char => !!char.citaf_signals))

watch(
  () => store.data,
  newVal => {
    if (newVal && currentTab.value !== 'Payload Diff') currentTab.value = 'Characters'
  }
)

const prettyJson = (obj: unknown) => {
  try {
    return JSON.stringify(obj, null, 2)
  } catch (err) {
    return String(err)
  }
}

const truncateContent = (text: string, limit = 180) => {
  if (!text) return ''
  return text.length > limit ? `${text.slice(0, limit)}...` : text
}

const formatScore = (value?: number | null) => (value === undefined || value === null ? '—' : value.toFixed(4))

const safeParse = <T,>(text: string): T | null => {
  if (!text || !text.trim()) return null
  return JSON.parse(text) as T
}

const loadChapterContext = async () => {
  parseError.value = null
  try {
    await store.loadByChapter({
      ...chapterForm,
    })
  } catch (err: any) {
    parseError.value = err?.message || '載入失敗'
  }
}

const loadRawContext = async () => {
  parseError.value = null
  try {
    const mergedContextPayload = safeParse<MergedContext>(rawForm.merged_context)
    const ragSnippetsPayload = safeParse<StoryEngineRagSnippet[]>(rawForm.rag_snippets)
    await store.loadByRawContext({
      project_id: rawForm.project_id,
      novel_id: rawForm.novel_id || null,
      chapter_id: rawForm.chapter_id || null,
      merged_context: mergedContextPayload,
      merged_context_text: rawForm.merged_context_text || null,
      rag_snippets: ragSnippetsPayload,
      use_rag: false,
    })
  } catch (err: any) {
    parseError.value = err?.message || '解析失敗，請檢查 JSON'
  }
}
</script>

<style scoped>
@import "tailwindcss";

.form-label {
  @apply flex flex-col gap-1 text-sm text-slate-800;
}
.form-input {
  @apply w-full rounded-lg border border-slate-200 px-3 py-2 text-sm shadow-inner focus:border-amber-500 focus:outline-none;
}
.form-textarea {
  @apply w-full rounded-lg border border-slate-200 px-3 py-2 text-sm shadow-inner focus:border-amber-500 focus:outline-none;
}
.form-checkbox {
  @apply h-4 w-4 rounded border-slate-300 text-amber-500 focus:ring-amber-500;
}
.primary-btn {
  @apply rounded-lg bg-amber-600 px-4 py-2 text-sm font-semibold text-white shadow transition hover:bg-amber-700 disabled:cursor-not-allowed disabled:bg-amber-300;
}
.secondary-btn {
  @apply rounded-lg border border-slate-300 px-4 py-2 text-sm font-semibold text-slate-800 transition hover:bg-slate-50 disabled:cursor-not-allowed disabled:opacity-60;
}
.tab-btn {
  @apply rounded-full border border-slate-200 px-3 py-1 text-sm font-semibold text-slate-700 transition hover:bg-slate-100 disabled:opacity-50;
}
.tab-btn-active {
  @apply border-amber-500 bg-amber-100 text-amber-800;
}
.info {
  @apply rounded-lg px-3 py-2 text-sm;
}
.info-loading {
  @apply bg-sky-50 text-sky-800;
}
.info-error {
  @apply bg-rose-50 text-rose-700;
}
.hint {
  @apply text-slate-600;
}
</style>
