<template>
  <div class="p-6 space-y-6">
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-800">RAG Ingestion v2.1</h1>
        <p class="text-sm text-gray-500">送出多份文件進入 RAG pipeline，檢查 chunking、cache 與去重結果。</p>
      </div>
      <div class="flex gap-2">
        <button
          class="px-3 py-2 text-sm border border-gray-300 rounded-md bg-white hover:bg-gray-50 text-gray-700"
          :disabled="loading"
          @click="addDocument"
        >
          新增文件
        </button>
        <button
          class="px-3 py-2 text-sm border border-gray-300 rounded-md bg-white hover:bg-gray-50 text-gray-700"
          @click="goToDebug"
        >
          RAG Debug
        </button>
      </div>
    </div>

    <div class="bg-white shadow rounded-lg p-4 border border-gray-200 space-y-4">
      <div class="grid grid-cols-1 md:grid-cols-3 gap-3 items-end">
        <label class="flex flex-col text-sm gap-1">
          <span class="text-gray-700">Project ID（可選）</span>
          <input
            v-model="projectId"
            type="text"
            class="border border-gray-300 rounded-md px-3 py-2 text-sm"
            placeholder="default"
          />
        </label>
        <div class="flex items-center gap-2">
          <button
            class="px-4 py-2 bg-indigo-600 text-white rounded-md text-sm disabled:opacity-50"
            :disabled="loading || !documents.length"
            @click="onIngest"
          >
            {{ loading ? 'Ingesting...' : '送出 ingest' }}
          </button>
          <span v-if="loading" class="text-xs text-gray-500">執行中，請稍候...</span>
        </div>
        <div class="flex items-center">
          <span v-if="formError" class="text-sm text-red-500">{{ formError }}</span>
          <span v-else-if="error" class="text-sm text-red-500">{{ error }}</span>
        </div>
      </div>
      <p class="text-xs text-gray-500">metadata 為 JSON object，若留空則預設為空物件，並會自動灌入 project_id。</p>
    </div>

    <div class="space-y-4">
      <div
        v-for="(doc, idx) in documents"
        :key="doc.id || idx"
        class="bg-white shadow rounded-lg border border-gray-200 overflow-hidden"
      >
        <div class="px-4 py-3 border-b border-gray-200 flex items-center justify-between">
          <div class="flex items-center gap-2">
            <div class="text-sm font-semibold text-gray-700">文件 #{{ idx + 1 }}</div>
            <div class="text-xs text-gray-500">可選 id + 內容類型</div>
          </div>
          <button
            class="text-xs text-red-500 hover:text-red-600 disabled:text-gray-400"
            :disabled="documents.length <= 1 || loading"
            @click="removeDocument(idx)"
          >
            移除
          </button>
        </div>
        <div class="p-4 space-y-3">
          <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
            <label class="flex flex-col text-sm gap-1">
              <span class="text-gray-700">Document ID（可選）</span>
              <input
                v-model="doc.id"
                type="text"
                class="border border-gray-300 rounded-md px-3 py-2 text-sm"
                placeholder="例如：faq.md"
                :disabled="loading"
              />
            </label>
            <label class="flex flex-col text-sm gap-1">
              <span class="text-gray-700">Content Type</span>
              <select
                v-model="doc.content_type"
                class="border border-gray-300 rounded-md px-3 py-2 text-sm"
                :disabled="loading"
              >
                <option v-for="opt in contentTypes" :key="opt.value" :value="opt.value">
                  {{ opt.label }}
                </option>
              </select>
            </label>
          </div>
          <label class="flex flex-col text-sm gap-1">
            <span class="text-gray-700">Metadata（JSON，可選）</span>
            <textarea
              v-model="metadataInputs[idx]"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm font-mono"
              rows="3"
              placeholder='例如：{ "category": "docs", "tags": ["faq"] }'
              :disabled="loading"
            ></textarea>
          </label>
          <label class="flex flex-col text-sm gap-1">
            <span class="text-gray-700">Content</span>
            <textarea
              v-model="doc.content"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
              rows="6"
              placeholder="輸入要 ingest 的全文..."
              :disabled="loading"
            ></textarea>
          </label>
        </div>
      </div>
      <button
        class="px-3 py-2 text-sm border border-dashed border-gray-300 rounded-md text-gray-700 bg-white hover:bg-gray-50"
        :disabled="loading"
        @click="addDocument"
      >
        + 新增文件
      </button>
    </div>

    <div class="bg-white shadow rounded-lg border border-gray-200 p-4 space-y-4">
      <div class="flex items-center justify-between">
        <div>
          <h2 class="text-lg font-semibold text-gray-800">Ingestion Report</h2>
          <p class="text-xs text-gray-500">顯示每次 ingest 的總結與逐文件結果。</p>
        </div>
        <div class="text-sm text-gray-500" v-if="lastReport?.success === false && lastReport.error">
          Pipeline 錯誤：{{ lastReport.error }}
        </div>
      </div>

      <div v-if="loading" class="text-sm text-gray-500">Ingesting... 請稍候。</div>
      <div v-else-if="lastReport">
        <div class="grid grid-cols-2 md:grid-cols-5 gap-3">
          <div v-for="item in reportSummary" :key="item.label" class="bg-gray-50 rounded-md p-3">
            <div class="text-xs text-gray-500">{{ item.label }}</div>
            <div class="text-lg font-semibold text-gray-800">{{ item.value }}</div>
          </div>
        </div>

        <div v-if="lastReport.documents.length" class="divide-y divide-gray-200 mt-4">
          <div
            v-for="(docReport, idx) in lastReport.documents"
            :key="docReport.document_id || idx"
            class="py-3"
          >
            <div class="flex items-center justify-between">
              <div class="text-sm font-medium text-gray-800">
                文件 #{{ idx + 1 }} ｜ {{ docReport.document_id || '未提供 ID' }}
              </div>
              <span
                class="text-xs px-2 py-1 rounded-full"
                :class="docReport.errors.length ? 'bg-red-100 text-red-600' : 'bg-emerald-100 text-emerald-700'"
              >
                {{ docReport.errors.length ? '有錯誤' : '成功' }}
              </span>
            </div>
            <div class="grid grid-cols-2 md:grid-cols-5 gap-3 text-xs text-gray-600 mt-2">
              <div>Chunks: {{ docReport.num_chunks }}</div>
              <div>Embeddings: {{ docReport.num_embedded }}</div>
              <div>Cache 命中: {{ docReport.num_from_cache }}</div>
              <div>跳過重複: {{ docReport.num_skipped_duplicate }}</div>
              <div v-if="docReport.errors.length">Errors: {{ docReport.errors.length }}</div>
            </div>
            <div v-if="docReport.errors.length" class="mt-2 text-xs text-red-600 space-y-1">
              <div v-for="(msg, eIdx) in docReport.errors" :key="eIdx">- {{ msg }}</div>
            </div>
            <div v-else class="mt-2 text-xs text-emerald-600">已寫入向量庫。</div>
          </div>
        </div>
        <div v-else class="text-sm text-gray-500 mt-2">沒有文件結果，可能全部被跳過或出錯。</div>
      </div>
      <div v-else class="text-sm text-gray-500">尚未執行 ingestion。</div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { storeToRefs } from 'pinia'
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import type { RagIngestDocument } from '@/api/rag'
import { useRagIngestStore } from '@/stores/ragIngestStore'

const router = useRouter()
const store = useRagIngestStore()
const { documents, lastReport, loading, error } = storeToRefs(store)

const projectId = ref<string>('')
const metadataInputs = ref<string[]>([])
const formError = ref<string | null>(null)

const contentTypes = [
  { value: 'text', label: 'Text' },
  { value: 'markdown', label: 'Markdown' },
  { value: 'code', label: 'Code' },
]

const ensureMetadataInputs = () => {
  const next = metadataInputs.value.slice(0, documents.value.length)
  while (next.length < documents.value.length) {
    const idx = next.length
    const sourceMeta = documents.value[idx]?.metadata
    const metaText =
      sourceMeta && typeof sourceMeta === 'object' && !Array.isArray(sourceMeta) && Object.keys(sourceMeta).length
        ? JSON.stringify(sourceMeta, null, 2)
        : ''
    next.push(metaText)
  }
  metadataInputs.value = next
}

watch(
  () => documents.value.length,
  () => ensureMetadataInputs(),
  { immediate: true },
)

const goToDebug = () => router.push({ name: 'RAGDebug' })

const parseMetadata = (raw: string, index: number): Record<string, unknown> | null => {
  const text = raw.trim()
  if (!text) return {}
  try {
    const parsed = JSON.parse(text)
    if (parsed && typeof parsed === 'object' && !Array.isArray(parsed)) {
      return parsed as Record<string, unknown>
    }
    formError.value = `文件 ${index + 1} 的 metadata 必須是 JSON object`
  } catch (err: unknown) {
    const message = err instanceof Error ? err.message : 'JSON 解析失敗'
    formError.value = `文件 ${index + 1} 的 metadata 解析失敗：${message}`
  }
  return null
}

const addDocument = () => {
  store.addDocument()
  ensureMetadataInputs()
}

const removeDocument = (index: number) => {
  store.removeDocument(index)
  metadataInputs.value.splice(index, 1)
}

const prepareDocuments = (): RagIngestDocument[] | null => {
  const prepared: RagIngestDocument[] = []
  for (let i = 0; i < documents.value.length; i += 1) {
    const doc = documents.value[i]
    const content = (doc.content || '').trim()
    if (!content) {
      formError.value = `文件 ${i + 1} 內容為空`
      return null
    }
    const metadata = parseMetadata(metadataInputs.value[i] || '', i)
    if (metadata === null) {
      return null
    }
    prepared.push({
      id: doc.id?.trim() || undefined,
      content,
      content_type: doc.content_type ?? 'text',
      metadata,
    })
  }
  formError.value = null
  return prepared
}

const onIngest = async () => {
  const docs = prepareDocuments()
  if (!docs) return
  await store.ingest({
    projectId: projectId.value || undefined,
    documents: docs,
  })
}

const reportSummary = computed(() => {
  if (!lastReport.value) return []
  return [
    { label: '文件數', value: lastReport.value.total_documents },
    { label: 'Chunk 數', value: lastReport.value.total_chunks },
    { label: 'Embeddings', value: lastReport.value.total_embedded },
    { label: 'Cache 命中', value: lastReport.value.total_from_cache },
    { label: '跳過重複', value: lastReport.value.total_skipped_duplicate },
  ]
})
</script>
