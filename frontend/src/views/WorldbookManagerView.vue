<template>
  <div class="p-6 space-y-4">
    <h1 class="text-2xl font-bold text-gray-800">Worldbook 管理</h1>
    <p class="text-sm text-gray-500">管理世界、角色、勢力等設定（骨架占位）。</p>

    <!-- RAG 概況 + RAG 快查 -->
    <div class="bg-white shadow rounded-lg p-4 border border-gray-200 space-y-3">
      <div class="flex items-center justify-between">
        <div>
          <h2 class="text-lg font-semibold text-gray-800">RAG 知識庫 & 世界書快查</h2>
          <p class="text-xs text-gray-500">
            查看已導入 RAG corpus 概況，並快速查詢與世界觀相關的片段。
          </p>
        </div>
        <div class="text-sm text-gray-600 flex items-center gap-2">
          <span v-if="ragAdminStore.loading">載入中…</span>
          <span v-if="ragAdminStore.error" class="text-red-500">{{ ragAdminStore.error }}</span>
        </div>
      </div>

      <div class="flex flex-wrap items-center gap-4 text-sm text-gray-700">
        <span>Documents：{{ ragAdminStore.corpus.length }}</span>
        <span>Chunks：{{ totalChunks }}</span>
        <button
          class="px-3 py-2 bg-indigo-600 text-white rounded-md text-xs"
          :disabled="ragAdminStore.loading"
          @click="ragAdminStore.loadCorpus"
        >
          重新載入
        </button>
      </div>

      <div class="space-y-2">
        <div class="flex items-center gap-2 flex-wrap">
          <input
            v-model="ragQuery"
            type="text"
            class="flex-1 min-w-[220px] border border-gray-300 rounded px-3 py-2 text-sm"
            placeholder="輸入關鍵詞（例：宗門、血脈、勢力名）"
            @keyup.enter="onRagSearch"
          />
          <input
            v-model.number="ragTopK"
            type="number"
            min="1"
            class="w-20 border border-gray-300 rounded px-2 py-2 text-sm"
          />
          <button
            class="px-3 py-2 bg-blue-600 text-white rounded-md text-sm"
            :disabled="ragLoading"
            @click="onRagSearch"
          >
            RAG 搜尋
          </button>
        </div>
        <div v-if="ragLoading" class="text-sm text-gray-500">搜尋中...</div>
        <div v-if="ragError" class="text-sm text-red-500">{{ ragError }}</div>

        <div class="space-y-2" v-if="limitedResults.length">
          <div
            v-for="(hit, idx) in limitedResults"
            :key="hit.id ?? hit.doc_id ?? idx"
            class="border border-gray-200 rounded p-2 bg-gray-50"
          >
            <div class="flex items-center justify-between text-xs text-gray-500">
              <span>score: {{ hit.score?.toFixed ? hit.score.toFixed(4) : hit.score }}</span>
              <span>{{ hit.metadata?.source_path || '未知來源' }}</span>
            </div>
            <p class="text-sm text-gray-800 line-clamp-2">{{ hit.text }}</p>
            <div class="text-xs text-gray-500 mt-1">
              {{ hit.metadata?.category || '未分類' }}
              <span v-if="Array.isArray(hit.metadata?.tags) && hit.metadata.tags.length">
                · {{ hit.metadata.tags.join('、') }}
              </span>
            </div>
          </div>
        </div>
        <p v-else class="text-sm text-gray-400">尚未有搜尋結果</p>
      </div>
    </div>

    <div class="grid md:grid-cols-2 gap-4">
      <div class="bg-white shadow rounded-lg p-4 border border-gray-200">
        <button
          class="px-3 py-2 bg-indigo-600 text-white rounded-md text-sm"
          @click="load"
        >
          載入世界書
        </button>
        <div v-if="store.loading" class="text-sm text-gray-500 mt-2">載入中...</div>
        <div v-if="store.error" class="text-sm text-red-500 mt-2">{{ store.error }}</div>
        <div class="mt-3 text-xs text-gray-500">
          提示：點擊名稱可直接帶入上方 RAG 快查並自動搜尋；同時載入詳情。
        </div>
        <ul class="mt-2 list-disc list-inside text-sm text-gray-700 space-y-1">
          <li
            v-for="entity in store.entities"
            :key="entity.id ?? entity.name"
            :class="selectedEntityId === (entity.id ?? entity.name) ? 'bg-indigo-50 rounded px-1' : ''"
          >
            <button
              class="font-medium text-indigo-700 hover:underline"
              @click="onEntityClick(entity)"
            >
              {{ entity.name || '未命名' }}
            </button>
            <span class="text-gray-500 ml-2">[{{ entity.entity_type }}]</span>
          </li>
          <li v-if="!store.entities.length" class="text-gray-400">暫無資料</li>
        </ul>
      </div>

      <div class="bg-white shadow rounded-lg p-4 border border-gray-200 space-y-2">
        <div class="flex items-center justify-between">
          <h3 class="text-lg font-semibold text-gray-800">世界書詳情</h3>
          <span v-if="store.contextLoading" class="text-xs text-gray-500">載入詳情中...</span>
        </div>
        <div v-if="store.contextError" class="text-sm text-red-500">
          {{ store.contextError }}
        </div>
        <div v-else-if="store.entityContext?.entity">
          <div class="text-sm text-gray-800 font-medium">
            {{ store.entityContext.entity.name || '未命名' }}
            <span class="text-xs text-gray-500 ml-1">[{{ store.entityContext.entity.entity_type }}]</span>
          </div>
          <p class="text-sm text-gray-700 whitespace-pre-line">
            {{ store.entityContext.entity.summary || '暫無摘要' }}
          </p>
          <div class="text-xs text-gray-600" v-if="store.entityContext.entity.tags?.length">
            Tags：{{ store.entityContext.entity.tags?.join('、') }}
          </div>
          <div class="border-t border-gray-200 pt-2 mt-2">
            <h4 class="text-sm font-semibold text-gray-800">最近筆記</h4>
            <p class="text-xs text-gray-500" v-if="!store.entityContext.recent_notes.length">暫無資料</p>
            <ul v-else class="text-sm text-gray-700 list-disc list-inside space-y-1">
              <li v-for="(note, idx) in store.entityContext.recent_notes" :key="idx">{{ note }}</li>
            </ul>
          </div>
          <div class="border-t border-gray-200 pt-2 mt-2">
            <h4 class="text-sm font-semibold text-gray-800">相關 RAG 片段</h4>
            <p v-if="store.entityContext.retrieval_provenance" class="text-xs text-gray-500 mt-1">
              檢索策略：{{ formatRetrievalStrategy(store.entityContext.retrieval_provenance.strategy) }}
              <span v-if="store.entityContext.retrieval_provenance.fallback_used">（已使用 hint fallback）</span>
            </p>
            <p class="text-xs text-gray-500" v-if="!store.entityContext.related_rag_snippets.length">暫無資料</p>
            <ul v-else class="text-sm text-gray-700 list-disc list-inside space-y-1">
              <li v-for="(snip, idx) in store.entityContext.related_rag_snippets" :key="idx">
                {{ snip.text }}
              </li>
            </ul>
          </div>
        </div>
        <p v-else class="text-sm text-gray-400">選擇左側世界書項目以查看詳情。</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import { useWorldbookStore, type WorldbookEntity } from '@/stores/worldbook'
import { useRagAdminStore } from '@/stores/ragAdminStore'
import { searchRAG, type RAGSearchResponse, type RAGChunk } from '@/api/rag'

const store = useWorldbookStore()
const load = () => store.fetchEntities()

const ragAdminStore = useRagAdminStore()
const ragResults = ref<RAGChunk[]>([])
const ragLoading = ref(false)
const ragError = ref<string | null>(null)
const ragQuery = ref('')
const ragTopK = ref(5)
const ragStore = reactive({
  query: ragQuery,
  topK: ragTopK,
  loading: ragLoading,
  error: ragError,
})

const totalChunks = computed(() =>
  ragAdminStore.corpus.reduce(
    (sum: number, d: { chunks_count?: number | null }) =>
      sum + (d.chunks_count || 0),
    0
  )
)
const limitedResults = computed<RAGChunk[]>(() => ragResults.value.slice(0, 3))
const formatRetrievalStrategy = (strategy?: string) => {
  switch (strategy) {
    case 'entity_linked':
      return '實體關聯優先'
    case 'hint_fallback':
      return '實體關聯優先，提示詞回退'
    case 'no_match':
      return '已查詢但無命中'
    case 'error':
      return '查詢失敗'
    default:
      return '暫無檢索'
  }
}
const onRagSearch = async () => {
  const q = (ragQuery.value || '').trim()
  if (!q) {
    ragError.value = '請輸入關鍵詞'
    ragResults.value = []
    return
  }
  ragLoading.value = true
  ragError.value = null
  try {
    const res: RAGSearchResponse = await searchRAG({ query: q, top_k: ragTopK.value })
    ragResults.value = res.hits || []
  } catch (err: any) {
    ragError.value = err?.message || '搜尋失敗'
    ragResults.value = []
  } finally {
    ragLoading.value = false
  }
}

const selectedEntityId = ref<string | number | null>(null)
const onEntityClick = (entity: WorldbookEntity) => {
  const name = entity?.name
  if (!name) return
  selectedEntityId.value = entity.id ?? entity.name ?? null
  const queryText = `${name} ${entity?.entity_type || ''}`.trim()
  ragQuery.value = queryText
  onRagSearch()
  store.selectEntity(entity)
  if (entity.id) {
    store.fetchEntityContext(entity.id)
  }
}

onMounted(() => {
  ragAdminStore.loadCorpus()
  store.fetchEntities()
})
</script>
