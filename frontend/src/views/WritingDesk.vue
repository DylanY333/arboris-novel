<template>
  <div class="p-6 space-y-4">
    <!-- 頁面標題與全局狀態 -->
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-800">Writing Desk｜一站式寫作工作台</h1>
        <p class="text-sm text-gray-500">
          集成 StoryEngine（大綱/章節/Debug）與 RAG Hybrid 搜尋，快速取得上下文與 rag_snippets。
        </p>
      </div>
      <div class="text-sm text-gray-500" v-if="loading">載入中...</div>
      <div class="text-sm text-red-500" v-if="error">{{ error }}</div>
    </div>

    <div class="bg-white border border-gray-200 rounded-lg shadow p-4 space-y-3">
      <div class="flex items-center justify-between">
        <div>
          <h2 class="text-lg font-semibold text-gray-800">WritingDesk Snapshot 索引</h2>
          <p class="text-sm text-gray-500">
            這裡顯示前端目前能讀到的 prompt snapshot index，避免 snapshot flow 只存在於 backend contract。
          </p>
        </div>
        <button
          class="px-3 py-2 bg-white border border-gray-300 text-gray-700 rounded-md text-sm hover:bg-gray-50"
          :disabled="snapshotLoading"
          @click="loadSnapshotIndex"
        >
          刷新 Snapshot
        </button>
      </div>

      <div v-if="snapshotLoading" class="text-sm text-gray-500">讀取 snapshot index 中...</div>
      <div v-else-if="snapshotError" class="text-sm text-red-500">{{ snapshotError }}</div>
      <div
        v-else-if="snapshotIndex?.availability === 'missing'"
        class="text-sm text-gray-500"
      >
        尚未生成 snapshot index；前端 wrapper 已就位，但目前沒有可展示的 snapshot 條目。
      </div>
      <div v-else class="grid md:grid-cols-4 gap-3 text-sm">
        <div class="rounded-md border border-gray-200 bg-gray-50 p-3">
          <div class="text-xs text-gray-500">索引版本</div>
          <div class="font-medium text-gray-800">{{ snapshotIndex?.version || 'v1' }}</div>
        </div>
        <div class="rounded-md border border-gray-200 bg-gray-50 p-3">
          <div class="text-xs text-gray-500">Snapshot 數量</div>
          <div class="font-medium text-gray-800">{{ snapshotCount }}</div>
        </div>
        <div class="rounded-md border border-gray-200 bg-gray-50 p-3">
          <div class="text-xs text-gray-500">最新 Snapshot</div>
          <div class="font-medium text-gray-800 break-all">
            {{ latestSnapshot?.snapshot_id?.slice(0, 16) || '無' }}
          </div>
        </div>
        <div class="rounded-md border border-gray-200 bg-gray-50 p-3">
          <div class="text-xs text-gray-500">來源 Task</div>
          <div class="font-medium text-gray-800 break-all">
            {{ latestSnapshot?.producer_task_id || '無' }}
          </div>
        </div>
      </div>
    </div>

    <!-- RAG 概況卡片 -->
    <RAGOverviewCard
      title="RAG 知識庫概況"
      description="了解已導入的文件數與 chunks，並快速前往管理/搜尋工具。"
      :documents="ragAdminStore.corpus.length"
      :chunks="totalChunks"
      :loading="ragAdminStore.loading"
      :error="ragAdminStore.error"
      :onReload="ragAdminStore.loadCorpus"
    >
      <div class="flex items-center gap-2 justify-end">
        <button class="px-3 py-2 bg-indigo-600 text-white rounded-md text-sm" @click="goIngestion">
          前往 RAG Ingestion
        </button>
        <button class="px-3 py-2 bg-blue-600 text-white rounded-md text-sm" @click="goDebug">
          前往 RAG Debug
        </button>
      </div>
    </RAGOverviewCard>

    <!-- 中段：左 StoryEngine ／ 右 RAG 快查 -->
    <div class="grid md:grid-cols-2 gap-4">
      <!-- 左欄：StoryEngine + 草稿編輯 -->
      <div class="space-y-4">
        <div class="bg-white border border-gray-200 rounded-lg shadow p-4 space-y-3">
          <h2 class="text-lg font-semibold text-gray-800">StoryEngine 控制區</h2>

          <label class="text-sm text-gray-700">Project ID</label>
          <input
            v-model="form.project_id"
            class="w-full border rounded px-3 py-2 text-sm"
            placeholder="project-id"
          />

          <label class="text-sm text-gray-700">Idea（大綱）</label>
          <textarea
            v-model="form.idea"
            class="w-full border rounded px-3 py-2 text-sm"
            rows="2"
            placeholder="故事想法"
          ></textarea>

          <label class="text-sm text-gray-700">Chapter Brief（章節/Debug）</label>
          <textarea
            v-model="form.chapter_brief"
            class="w-full border rounded px-3 py-2 text-sm"
            rows="3"
            placeholder="章節簡介 / 摘要"
          ></textarea>
          <div class="flex justify-end gap-2">
            <button
              class="px-2 py-1 text-xs text-gray-700 border border-gray-300 rounded-md bg-white hover:bg-gray-50"
              @click="loadDemoForm"
            >
              載入 Demo 範例
            </button>
            <button
              class="px-2 py-1 text-xs text-indigo-700 border border-indigo-200 rounded-md bg-white hover:bg-indigo-50"
              @click="saveCurrentForm"
            >
              保存當前填寫
            </button>
            <button
              class="px-2 py-1 text-xs text-indigo-700 border border-indigo-200 rounded-md"
              @click="onRagSearchFromChapterBrief"
            >
              用章節簡介搜尋 RAG
            </button>
          </div>

          <div class="flex flex-wrap gap-2">
            <button
              class="px-3 py-2 bg-indigo-600 text-white rounded-md text-sm"
              :disabled="loading"
              @click="onGenerateOutline"
            >
              生成大綱
            </button>
            <button
              class="px-3 py-2 bg-green-600 text-white rounded-md text-sm"
              :disabled="loading"
              @click="onGenerateChapter"
            >
              生成章節
            </button>
            <button
              class="px-3 py-2 bg-gray-800 text-white rounded-md text-sm"
              :disabled="loading"
              @click="onFetchDebug"
            >
              拉取 Debug Payload
            </button>
          </div>
        </div>

        <WDOpenClawAssistantPanel
          :project-id="form.project_id"
          :chapter-id="chapterResult?.chapter_id || null"
        />

        <div class="bg-white border border-gray-200 rounded-lg shadow p-4 space-y-2">
          <div class="flex items-center justify-between">
            <h3 class="text-md font-semibold text-gray-800">章節編輯器（草稿）</h3>
            <button
              class="px-2 py-1 text-xs border border-indigo-200 text-indigo-700 rounded-md bg-white hover:bg-indigo-50"
              @click="useDraftForPolishAndGenerate"
            >
              用草稿潤色生成章節
            </button>
          </div>
          <textarea
            v-model="chapterDraft"
            class="w-full border rounded px-3 py-2 text-sm"
            rows="8"
            placeholder="在這裡編輯你的章節草稿..."
          ></textarea>
        </div>
      </div>

      <!-- RAG 快速查詢區 -->
      <div class="bg-white border border-gray-200 rounded-lg shadow p-4 space-y-3">
        <h2 class="text-lg font-semibold text-gray-800">RAG 快速查詢</h2>

        <div class="flex items-center gap-2 flex-wrap">
          <input
            v-model="ragStore.query"
            type="text"
            class="flex-1 min-w-[200px] border rounded px-3 py-2 text-sm"
            placeholder="輸入查詢（例：靈玉佩 試煉）"
            @keyup.enter="onRagSearch"
          />
          <div class="flex items-center gap-2">
          <input
            v-model.number="ragStore.topK"
            type="number"
            min="1"
            class="w-20 border rounded px-2 py-2 text-sm"
          />
            <div class="flex items-center gap-1">
              <button
                v-for="preset in presets"
                :key="preset"
                class="px-2 py-1 border rounded text-xs"
                :class="
                  ragStore.topK === preset
                    ? 'border-indigo-500 text-indigo-700 bg-indigo-50'
                    : 'border-gray-300 text-gray-700'
                "
                @click="setTopK(preset)"
              >
                {{ preset }}
              </button>
            </div>
          </div>
          <button
            class="px-3 py-2 bg-blue-600 text-white rounded-md text-sm"
            :disabled="ragStore.loading"
            @click="onRagSearch"
          >
            RAG 搜尋
          </button>
          <button
            class="px-3 py-2 bg-gray-100 text-gray-700 border border-gray-300 rounded-md text-sm"
            :disabled="!ragStore.query?.trim()"
            @click="onViewInDebug"
          >
            在 Debug 中檢視
          </button>
        </div>

        <div class="flex flex-wrap items-center gap-3 text-xs text-gray-600">
          <div class="flex items-center gap-1">
            <span>Category 篩選</span>
            <input
              v-model="categoryFilter"
              type="text"
              class="border border-gray-300 rounded px-2 py-1 text-xs"
              placeholder="包含字串（不分大小寫）"
            />
          </div>
          <div class="flex items-center gap-1">
            <span>Tags 篩選</span>
            <input
              v-model="tagsFilter"
              type="text"
              class="border border-gray-300 rounded px-2 py-1 text-xs"
              placeholder="逗號分隔關鍵字"
            />
          </div>
        </div>

        <div v-if="ragStore.loading" class="text-sm text-gray-500">搜尋中...</div>
        <div v-if="ragStore.error" class="text-sm text-red-500">{{ ragStore.error }}</div>

        <div class="flex items-center justify-between text-xs text-gray-600">
          <div>
            共 {{ ragStore.total }} 筆 · 每頁 {{ ragStore.pageSize }} · 第 {{ ragStore.page }} / {{ ragTotalPages }} 頁
          </div>
          <div class="flex items-center gap-2">
            <button
              class="px-2 py-1 border border-gray-300 rounded-md bg-white hover:bg-gray-50 disabled:opacity-50"
              :disabled="ragStore.page <= 1 || ragStore.loading"
              @click="onPrevRagPage"
            >
              上一頁
            </button>
            <button
              class="px-2 py-1 border border-gray-300 rounded-md bg-white hover:bg-gray-50 disabled:opacity-50"
              :disabled="!ragCanNextPage || ragStore.loading"
              @click="onNextRagPage"
            >
              下一頁
            </button>
          </div>
        </div>

        <div class="space-y-2 max-h-64 overflow-auto" v-if="filteredResults.length">
          <div
            v-for="hit in filteredResults"
            :key="ragHitKey(hit)"
            class="border border-gray-200 rounded p-2 bg-gray-50"
          >
            <div class="flex items-center justify-between text-xs text-gray-500">
              <span>score: {{ (hit.hybrid_score ?? hit.score ?? 0).toFixed(4) }}</span>
              <span>{{ hit.metadata?.source_path || '未知來源' }}</span>
            </div>
            <p
              class="text-sm text-gray-800"
              :class="isHitExpanded(ragHitKey(hit)) ? 'max-h-40 overflow-auto' : 'line-clamp-2'"
            >
              <!-- TODO: migrate off legacy text once all clients rely on content -->
              {{ hit.content || hit.text }}
            </p>
            <div class="text-xs text-gray-500 mt-1 flex items-center gap-2">
              <span>{{ hit.metadata?.category || '未分類' }}</span>
              <span v-if="Array.isArray(hit.metadata?.tags) && hit.metadata.tags.length">
                · {{ hit.metadata.tags.join('、') }}
              </span>
            </div>
            <div class="text-right space-x-2">
              <button
                class="text-xs text-indigo-600 underline"
                @click="openFullText(hit)"
              >
                展開全文
              </button>
              <button
                class="text-xs text-emerald-600 underline"
                @click="appendHitToChapterBrief(hit)"
              >
                插入章節簡介
              </button>
              <button
                class="text-xs text-blue-600 underline"
                @click="appendHitToChapterDraft(hit)"
              >
                插入章節草稿
              </button>
              <button
                class="text-xs text-gray-600 underline"
                @click="toggleHitExpand(hit)"
              >
                {{ isHitExpanded(ragHitKey(hit)) ? '收起預覽' : '展開預覽' }}
              </button>
            </div>
          </div>
        </div>
        <p v-else class="text-sm text-gray-400">尚未有搜尋結果</p>
      </div>
    </div>

    <!-- 底部結果區：大綱 / 章節 / RAG 片段 -->
    <div class="grid md:grid-cols-3 gap-4">
      <!-- 大綱結果 -->
      <div class="bg-white border border-gray-200 rounded-lg shadow p-4 space-y-2">
        <h3 class="text-md font-semibold text-gray-800">大綱結果</h3>
        <div v-if="outlineResult?.data?.outline?.length">
          <ul class="space-y-1 text-sm text-gray-800">
            <li
              v-for="node in outlineResult.data.outline"
              :key="node.id"
              class="border-b pb-1"
            >
              <div class="font-medium">{{ node.title || node.id }}</div>
              <div class="text-gray-600">{{ node.summary }}</div>
            </li>
          </ul>
        </div>
        <pre v-else class="text-xs text-gray-500 whitespace-pre-wrap">
{{ outlineResult?.data ? pretty(outlineResult.data) : '尚未生成大綱' }}
        </pre>
      </div>

      <!-- 章節結果 -->
      <div class="bg-white border border-gray-200 rounded-lg shadow p-4 space-y-2">
        <h3 class="text-md font-semibold text-gray-800">章節結果</h3>
        <div class="flex items-center justify-between text-xs text-gray-600">
          <span>模型：{{ chapterResult?.meta?.model || '未知' }}</span>
          <div class="flex items-center gap-2">
            <button
              class="px-2 py-1 text-xs border border-gray-300 rounded-md bg-white hover:bg-gray-50 text-gray-700"
              @click="loadChapterToEditor"
            >
              載入到章節編輯器
            </button>
            <button
              class="px-2 py-1 text-xs border border-indigo-200 rounded-md bg-white hover:bg-indigo-50 text-indigo-700"
              @click="overrideChapterResultWithDraft"
            >
              用草稿覆蓋章節結果
            </button>
          </div>
        </div>
        <pre class="text-sm text-gray-800 whitespace-pre-wrap">
{{ displayedChapterText }}
        </pre>
      </div>

      <!-- Debug Payload / rag_snippets -->
      <div class="bg-white border border-gray-200 rounded-lg shadow p-4 space-y-2">
        <h3 class="text-md font-semibold text-gray-800">RAG 片段（Debug Payload）</h3>
        <div
          v-if="previewRagSnippets.length"
          class="space-y-2 max-h-72 overflow-auto"
        >
          <div
            v-for="(snip, idx) in previewRagSnippets"
            :key="idx"
            class="border border-gray-200 rounded p-2 bg-gray-50"
          >
            <div class="flex items-center justify-between text-xs text-gray-500">
              <span>#{{ idx + 1 }} · {{ snip.category || '未分類' }}</span>
              <span>
                score:
                {{ snip.score?.toFixed ? snip.score.toFixed(4) : snip.score }}
              </span>
            </div>
            <p class="text-sm text-gray-800 line-clamp-2">{{ snip.content }}</p>
            <div class="text-xs text-gray-500 mt-1">
              {{ snip.source_path || '未知來源' }}
              <span v-if="snip.tags?.length"> · {{ snip.tags.join('、') }}</span>
            </div>
          </div>
        </div>
        <p v-else class="text-sm text-gray-400">尚未拉取或無 RAG 片段</p>
      </div>

      <EvaluatorPreviewPanel
        :evaluatorContext="evaluatorContext"
        :warnings="warnings"
        :decisionTrace="decisionTrace"
      />
    </div>

    <!-- Full Text Modal -->
    <div
      v-if="showFullTextModal"
      class="fixed inset-0 bg-black bg-opacity-40 flex items-center justify-center z-50"
    >
      <div class="bg-white rounded-lg shadow-lg w-full max-w-3xl p-4 space-y-3">
        <div class="flex items-center justify-between">
          <div class="text-sm text-gray-700">
            {{ selectedHit?.metadata?.source_path || '全文檢視' }}
          </div>
          <button class="text-sm text-gray-600" @click="closeFullText">關閉</button>
        </div>
        <div class="text-sm text-gray-900 whitespace-pre-line max-h-[60vh] overflow-auto">
          {{ selectedHit?.content ?? selectedHit?.text }}
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { reactive, computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useStoryEngineStore } from '@/stores/storyEngine'
import { useRagStore } from '@/stores/rag'
import { useRagAdminStore } from '@/stores/ragAdminStore'
import { WritingDeskSnapshotsAPI, type WritingDeskSnapshotIndex } from '@/api/writingdeskSnapshots'
import type { RagHit } from '@/stores/rag'
import RAGOverviewCard from '@/components/RAGOverviewCard.vue'
import EvaluatorPreviewPanel from '@/components/EvaluatorPreviewPanel.vue'
import WDOpenClawAssistantPanel from '@/components/writing-desk/WDOpenClawAssistantPanel.vue'

const FORM_STORAGE_KEY = 'writing_desk_form_v1'

const storyStore = useStoryEngineStore()
const ragStore = useRagStore()
const ragAdminStore = useRagAdminStore()
const router = useRouter()

const ragHitKey = (hit: RagHit) => hit.doc_id || hit.id || String(hit.chunk_id ?? hit.chunk_index ?? '')

const form = reactive({
  project_id: '',
  idea: '',
  chapter_brief: '',
  target_lang: 'zh-CN',
})

const loading = computed(
  () => storyStore.loading || ragStore.loading || ragAdminStore.loading
)
const error = computed(
  () => storyStore.error || ragStore.error || ragAdminStore.error
)
const toRecord = (val: unknown): Record<string, any> | null =>
  val && typeof val === 'object' ? (val as Record<string, any>) : null

const outlineResult = computed<Record<string, any> | null>(() =>
  toRecord(storyStore.outlineResult)
)
const chapterResult = computed<Record<string, any> | null>(() =>
  toRecord(storyStore.chapterResult)
)
const payloadPreview = computed<Record<string, any> | null>(() =>
  toRecord(storyStore.payloadPreview)
)
const payloadPreviewPayload = computed<Record<string, any> | null>(() => {
  if (!payloadPreview.value) return null
  const rawPayload = payloadPreview.value.payload
  return rawPayload && typeof rawPayload === 'object'
    ? (rawPayload as Record<string, any>)
    : payloadPreview.value
})
const payloadPreviewContext = computed<Record<string, any> | null>(() =>
  toRecord(payloadPreviewPayload.value?.context)
)
const payloadV3 = computed<Record<string, any> | null>(() =>
  toRecord(payloadPreviewPayload.value?.payload_v3) ||
  toRecord(payloadPreviewContext.value?.payload_v3)
)
const orchestratorContext = computed<Record<string, any> | null>(() =>
  toRecord(payloadV3.value?.orchestrator_context) ||
  toRecord(payloadPreviewContext.value?.payload_v3?.orchestrator_context)
)
const evaluatorContext = computed<Record<string, any> | null>(() =>
  toRecord(payloadV3.value?.evaluator_context)
)
const warnings = computed<unknown[] | null>(() =>
  (orchestratorContext.value?.warnings as unknown[] | null | undefined) ?? null
)
const decisionTrace = computed<Record<string, any> | null>(() =>
  (orchestratorContext.value?.decision_trace as Record<string, any> | null | undefined) ?? null
)
const previewRagSnippets = computed(() =>
  payloadPreviewContext.value?.compat_v2?.rag_snippets || []
)
const chapterResultOverride = ref<string | null>(null)
const snapshotIndex = ref<WritingDeskSnapshotIndex | null>(null)
const snapshotLoading = ref(false)
const snapshotError = ref<string | null>(null)
const totalChunks = computed(() =>
  ragAdminStore.corpus.reduce(
    (sum: number, d: { chunks_count?: number | null }) =>
      sum + (d.chunks_count || 0),
    0
  )
)
const displayedChapterText = computed(
  () =>
    chapterResultOverride.value ??
    (chapterResult.value?.data?.text || '尚未生成章節')
)
const snapshotCount = computed(() => snapshotIndex.value?.snapshots?.length ?? 0)
const latestSnapshot = computed(() => snapshotIndex.value?.snapshots?.[0] ?? null)

const presets = [5, 10, 20, 50]

const selectedHit = ref<RagHit | null>(null)
const showFullTextModal = ref(false)
const chapterDraft = ref<string>('')
const categoryFilter = ref('')
const tagsFilter = ref('')
const expandedHitMap = ref<Record<string, boolean>>({})
const ragTotalPages = computed(() => ragStore.totalPages)
const ragCanNextPage = computed(() => ragStore.canLoadNext)

const pretty = (obj: any) => {
  try {
    return JSON.stringify(obj, null, 2)
  } catch {
    return String(obj)
  }
}

const onGenerateOutline = () => {
  storyStore.runGenerateOutline({
    project_id: form.project_id,
    novel_id: null,
    idea: form.idea,
    target_lang: form.target_lang,
    style_prefs: null,
  })
}

const onGenerateChapter = () => {
  chapterResultOverride.value = null
  storyStore.runGenerateChapter({
    project_id: form.project_id,
    novel_id: null,
    chapter_id: null,
    outline_node_id: null,
    chapter_brief: form.chapter_brief,
    target_lang: form.target_lang,
    style_prefs: null,
  })
}

const onFetchDebug = () => {
  storyStore.fetchDebugPayload({
    project_id: form.project_id,
    novel_id: null,
    chapter_id: null,
    outline_node_id: null,
    chapter_brief: form.chapter_brief,
    target_lang: form.target_lang,
    style_prefs: null,
  })
}

const onRagSearch = () => {
  ragStore.page = 1
  ragStore.search()
}

const setTopK = (value: number) => {
  ragStore.topK = value
  ragStore.page = 1
  ragStore.search({ page: 1, page_size: value, top_k: value })
}

// RAG 前端篩選結果
const filteredResults = computed(() => {
  const norm = (s: string) => s.toLowerCase()
  const cat = norm(categoryFilter.value || '')
  const tagInput = tagsFilter.value
    .split(/[,，]/)
    .map((t) => norm(t.trim()))
    .filter((t) => t.length > 0)

  return ragStore.results.filter((hit) => {
    const hitCat = hit.metadata?.category ? norm(hit.metadata.category) : ''
    const catPass = cat ? hitCat.includes(cat) : true

    const hitTags = Array.isArray(hit.metadata?.tags) ? hit.metadata.tags.map((t) => norm(String(t))) : []
    const tagPass =
      tagInput.length === 0
        ? true
        : tagInput.some((kw) => hitTags.some((t) => t.includes(kw)))

    return catPass && tagPass
  })
})

// 從 WritingDesk 跳轉到 RAG Debug，帶上目前 query/topK
const onViewInDebug = () => {
  if (!ragStore.query?.trim()) return
  router.push({
    path: '/rag-debug',
    query: {
      q: ragStore.query,
      k: String(ragStore.topK),
    },
  })
}

const openFullText = (hit: RagHit) => {
  selectedHit.value = hit
  showFullTextModal.value = true
}

const closeFullText = () => {
  showFullTextModal.value = false
  selectedHit.value = null
}

// 從章節簡介一鍵觸發 RAG 搜尋
const onRagSearchFromChapterBrief = () => {
  const currentBrief = (form.chapter_brief || '').trim()
  const fallbackIdea = (form.idea || '').trim()
  const queryText = currentBrief || fallbackIdea
  if (!queryText) return
  ragStore.query = queryText
  ragStore.page = 1
  ragStore.search()
}

// 將 RAG 命中文本插入章節簡介
const appendHitToChapterBrief = (hit: RagHit) => {
  const content = hit.content ?? hit.text ?? ''
  const current = (form.chapter_brief || '').trim()
  if (!current) {
    form.chapter_brief = content
  } else {
    form.chapter_brief = `${current}\n\n${content}`
  }
}

// 將 RAG 命中文本插入章節草稿
const appendHitToChapterDraft = (hit: RagHit) => {
  const content = hit.content ?? hit.text ?? ''
  const current = (chapterDraft.value || '').trim()
  if (!current) {
    chapterDraft.value = content
  } else {
    chapterDraft.value = `${current}\n\n${content}`
  }
}

const isHitExpanded = (id: string) => !!expandedHitMap.value[id]
const toggleHitExpand = (hit: RagHit) => {
  const id = ragHitKey(hit)
  expandedHitMap.value = {
    ...expandedHitMap.value,
    [id]: !expandedHitMap.value[id],
  }
}

// 將章節結果載入到章節編輯器
const loadChapterToEditor = () => {
  const text = chapterResult.value?.data?.text || ''
  if (!text) return
  chapterDraft.value = text
}

// 使用草稿覆蓋章節簡介並生成新章節
const useDraftAsNewBriefAndGenerate = () => {
  const draft = (chapterDraft.value || '').trim()
  if (!draft) {
    alert('目前草稿為空，無法覆蓋章節簡介。')
    return
  }
  form.chapter_brief = draft
  onGenerateChapter()
}

// 用草稿潤色生成章節
const useDraftForPolishAndGenerate = () => {
  const draft = (chapterDraft.value || '').trim()
  if (!draft) {
    alert('目前草稿為空，無法進行潤色。')
    return
  }
  form.chapter_brief =
    '【潤色模式】請根據以下草稿進行重寫與潤色，保持故事走向一致，提升文筆與節奏。\n\n' +
    chapterDraft.value
  onGenerateChapter()
}

// 用草稿覆蓋章節結果（僅前端顯示）
const overrideChapterResultWithDraft = () => {
  const draft = (chapterDraft.value || '').trim()
  if (!draft) {
    alert('目前草稿為空，無法覆蓋章節結果。')
    return
  }
  chapterResultOverride.value = chapterDraft.value
}

const goIngestion = () => router.push('/rag-ingestion')
const goDebug = () => router.push('/rag-debug')
const onPrevRagPage = () => {
  if (ragStore.page > 1) {
    void ragStore.prevPage()
  }
}
const onNextRagPage = () => {
  if (!ragStore.loading && ragCanNextPage.value) {
    void ragStore.nextPage()
  }
}

// 載入 Demo 表單內容
const loadDemoForm = () => {
  form.project_id = 'demo-project'
  form.idea = '主角初入宗門，懷抱神秘血脈，面臨試煉與暗潮。'
  form.chapter_brief = '本章描述主角第一次試煉，邂逅線索與潛在盟友，並埋下衝突伏筆。'
}

// 保存當前填寫到 localStorage
const saveCurrentForm = () => {
  const payload = {
    project_id: form.project_id,
    idea: form.idea,
    chapter_brief: form.chapter_brief,
    target_lang: form.target_lang,
  }
  try {
    localStorage.setItem(FORM_STORAGE_KEY, JSON.stringify(payload))
  } catch (err) {
    console.warn('保存表單失敗', err)
  }
}

const loadSnapshotIndex = async () => {
  snapshotLoading.value = true
  snapshotError.value = null
  try {
    snapshotIndex.value = await WritingDeskSnapshotsAPI.getIndex()
  } catch (err) {
    snapshotError.value = err instanceof Error ? err.message : '讀取 snapshot index 失敗'
  } finally {
    snapshotLoading.value = false
  }
}

onMounted(() => {
  ragAdminStore.loadCorpus()
  void loadSnapshotIndex()
  try {
    const saved = localStorage.getItem(FORM_STORAGE_KEY)
    if (saved) {
      const parsed = JSON.parse(saved)
      if (parsed && typeof parsed === 'object') {
        form.project_id = parsed.project_id ?? form.project_id
        form.idea = parsed.idea ?? form.idea
        form.chapter_brief = parsed.chapter_brief ?? form.chapter_brief
        form.target_lang = parsed.target_lang ?? form.target_lang
      }
    }
  } catch (err) {
    console.warn('載入保存的表單失敗', err)
  }
})
</script>

<style scoped>
.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
