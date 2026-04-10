<template>
  <div class="p-6 space-y-6">
    <div>
      <h1 class="text-2xl font-bold text-gray-800">Worldbook 管理</h1>
      <p class="text-sm text-gray-500">
        以瀏覽樹管理世界、角色、勢力與條目；主入口不靠文字搜尋，改以當前 scope 的真實類型與標籤導航。
      </p>
    </div>

    <section class="bg-white shadow rounded-lg p-4 border border-gray-200 space-y-3">
      <div class="flex items-center justify-between gap-4">
        <div>
          <h2 class="text-lg font-semibold text-gray-800">RAG 知識庫 & 世界書快查</h2>
          <p class="text-xs text-gray-500">
            選取條目後會自動帶入查詢；保留手動輸入作為進階快查，但不作為主瀏覽入口。
          </p>
        </div>
        <div class="text-sm text-gray-600 flex items-center gap-2">
          <span v-if="ragAdminStore.loading">載入中…</span>
          <span v-else class="text-xs text-gray-500">Documents：{{ ragAdminStore.corpus.length }} · Chunks：{{ totalChunks }}</span>
          <span v-if="ragAdminStore.error" class="text-red-500">{{ ragAdminStore.error }}</span>
        </div>
      </div>

      <div class="flex flex-wrap items-center gap-4 text-sm text-gray-700">
        <span>目前 scope：{{ scopeDescription }}</span>
        <button
          class="px-3 py-2 bg-indigo-600 text-white rounded-md text-xs"
          :disabled="ragAdminStore.loading"
          @click="ragAdminStore.loadCorpus"
        >
          重新載入知識庫
        </button>
      </div>

      <div class="space-y-2">
        <div class="flex items-center gap-2 flex-wrap">
          <input
            v-model="ragQuery"
            type="text"
            class="flex-1 min-w-[220px] border border-gray-300 rounded px-3 py-2 text-sm"
            placeholder="選取條目後會自動帶入；也可自行追加關鍵詞"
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

        <div v-if="limitedResults.length" class="space-y-2">
          <div
            v-for="(hit, idx) in limitedResults"
            :key="hit.id ?? hit.doc_id ?? idx"
            class="border border-gray-200 rounded p-2 bg-gray-50"
          >
            <div class="flex items-center justify-between text-xs text-gray-500 gap-2">
              <span>score: {{ hit.score?.toFixed ? hit.score.toFixed(4) : hit.score }}</span>
              <span class="truncate">{{ hit.metadata?.source_path || '未知來源' }}</span>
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
    </section>

    <div class="grid xl:grid-cols-[360px_minmax(0,1fr)] gap-4">
      <aside class="space-y-4">
        <section class="bg-white shadow rounded-lg p-4 border border-gray-200 space-y-4">
          <div class="flex items-start justify-between gap-3">
            <div>
              <h2 class="text-lg font-semibold text-gray-800">瀏覽索引</h2>
              <p class="text-xs text-gray-500">
                依目前已載入條目的實際 entity type 與 tags 建立 browse tree。
              </p>
            </div>
            <div class="flex gap-2">
              <button
                class="px-3 py-2 rounded-md border border-gray-300 text-sm text-gray-700"
                :disabled="store.loading"
                @click="loadWorldbook()"
              >
                重新載入
              </button>
              <button
                class="px-3 py-2 rounded-md bg-indigo-600 text-white text-sm"
                @click="startCreate"
              >
                新增條目
              </button>
            </div>
          </div>

          <div v-if="store.loading" class="text-sm text-gray-500">正在載入世界書條目...</div>
          <div v-else-if="!typeNodes.length" class="rounded-lg border border-dashed border-gray-300 bg-gray-50 p-4 space-y-2">
            <p class="text-sm font-medium text-gray-700">目前這個 scope 還沒有世界書條目</p>
            <p class="text-xs text-gray-500">
              提供的 evidence snapshot 曾出現零筆資料，因此空態必須可操作；這不代表系統永遠沒有資料。
            </p>
            <button
              class="px-3 py-2 rounded-md bg-indigo-600 text-white text-sm"
              @click="startCreate"
            >
              建立第一筆條目
            </button>
          </div>
          <template v-else>
            <div class="space-y-2">
              <div class="text-xs font-semibold uppercase tracking-wide text-gray-500">Level 1 · 類型</div>
              <div class="flex flex-wrap gap-2">
                <button
                  v-for="node in typeNodes"
                  :key="node.key"
                  type="button"
                  class="inline-flex items-center gap-2 rounded-full border px-3 py-1.5 text-sm"
                  :class="selectedTypeKey === node.key
                    ? 'border-indigo-600 bg-indigo-50 text-indigo-700'
                    : 'border-gray-300 text-gray-700 hover:border-indigo-300 hover:text-indigo-700'"
                  @click="selectTypeNode(node.key)"
                >
                  <span>{{ node.label }}</span>
                  <span class="rounded-full bg-white/80 px-2 py-0.5 text-xs">{{ node.count }}</span>
                </button>
              </div>
            </div>

            <div class="space-y-2">
              <div class="text-xs font-semibold uppercase tracking-wide text-gray-500">Level 2 · 分類</div>
              <div class="flex flex-wrap gap-2">
                <button
                  v-for="bucket in bucketOptions"
                  :key="bucket.value"
                  type="button"
                  class="inline-flex items-center gap-2 rounded-full border px-3 py-1.5 text-sm"
                  :class="selectedBucket === bucket.value
                    ? 'border-emerald-600 bg-emerald-50 text-emerald-700'
                    : 'border-gray-300 text-gray-700 hover:border-emerald-300 hover:text-emerald-700'"
                  @click="selectedBucket = bucket.value"
                >
                  <span>{{ bucket.label }}</span>
                  <span class="rounded-full bg-white/80 px-2 py-0.5 text-xs">{{ bucket.count }}</span>
                </button>
              </div>
            </div>

            <div v-if="selectedBucket === 'tagged'" class="space-y-2">
              <div class="text-xs font-semibold uppercase tracking-wide text-gray-500">Level 3 · 標籤</div>
              <div v-if="!tagLeafNodes.length" class="text-sm text-gray-500">
                目前這個類型沒有已標籤條目。
              </div>
              <div v-else class="max-h-56 overflow-auto space-y-2 pr-1">
                <button
                  v-for="leaf in tagLeafNodes"
                  :key="leaf.value"
                  type="button"
                  class="w-full flex items-center justify-between rounded-lg border px-3 py-2 text-left text-sm"
                  :class="selectedTagLeaf === leaf.value
                    ? 'border-indigo-600 bg-indigo-50 text-indigo-700'
                    : 'border-gray-200 text-gray-700 hover:border-indigo-300 hover:text-indigo-700'"
                  @click="selectedTagLeaf = leaf.value"
                >
                  <span class="truncate pr-3">{{ leaf.value }}</span>
                  <span class="text-xs text-gray-500">{{ leaf.count }}</span>
                </button>
              </div>
            </div>
          </template>
        </section>

        <section class="bg-white shadow rounded-lg p-4 border border-gray-200 space-y-3">
          <div class="flex items-center justify-between gap-3">
            <div>
              <h2 class="text-lg font-semibold text-gray-800">條目清單</h2>
              <p class="text-xs text-gray-500">
                目前節點：{{ currentTreeSummary }}
              </p>
            </div>
            <span class="rounded-full bg-gray-100 px-2.5 py-1 text-xs text-gray-600">{{ filteredEntities.length }} 筆</span>
          </div>

          <div v-if="store.error" class="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-600">
            {{ store.error }}
          </div>

          <div v-if="!typeNodes.length && !store.loading" class="text-sm text-gray-500">
            先建立條目，瀏覽樹才會展開。
          </div>

          <ul v-else-if="filteredEntities.length" class="space-y-2">
            <li v-for="entity in filteredEntities" :key="entity.id ?? `${entity.name}-${entity.entity_type}`">
              <button
                type="button"
                class="w-full rounded-lg border px-3 py-3 text-left transition"
                :class="isSelectedEntity(entity)
                  ? 'border-indigo-600 bg-indigo-50 shadow-sm'
                  : 'border-gray-200 hover:border-indigo-300 hover:bg-gray-50'"
                @click="onEntityClick(entity)"
              >
                <div class="flex items-start justify-between gap-3">
                  <div class="min-w-0">
                    <div class="font-medium text-gray-800 truncate">{{ entity.name || '未命名' }}</div>
                    <div class="text-xs text-gray-500 mt-1">{{ displayTypeLabel(entity.entity_type) }}</div>
                  </div>
                  <span
                    v-if="isSelectedEntity(entity)"
                    class="rounded-full bg-white px-2 py-0.5 text-[11px] text-indigo-700"
                  >
                    已選取
                  </span>
                </div>
                <p v-if="entity.summary" class="mt-2 text-xs text-gray-600 line-clamp-2">{{ entity.summary }}</p>
                <div class="mt-2 flex flex-wrap gap-1">
                  <template v-if="normalizedEntityTags(entity).length">
                    <span
                      v-for="tag in normalizedEntityTags(entity).slice(0, 4)"
                      :key="tag"
                      class="rounded-full bg-gray-100 px-2 py-0.5 text-[11px] text-gray-600"
                    >
                      {{ tag }}
                    </span>
                  </template>
                  <span v-else class="rounded-full bg-gray-100 px-2 py-0.5 text-[11px] text-gray-500">
                    未分類
                  </span>
                </div>
              </button>
            </li>
          </ul>
          <div v-else class="rounded-lg border border-dashed border-gray-300 bg-gray-50 px-4 py-5 text-sm text-gray-500">
            此瀏覽節點目前沒有條目。你可以切換節點，或在右側直接建立新條目。
          </div>
        </section>
      </aside>

      <section class="space-y-4">
        <section class="bg-white shadow rounded-lg p-4 border border-gray-200 space-y-4">
          <div class="flex items-start justify-between gap-3">
            <div>
              <h2 class="text-lg font-semibold text-gray-800">{{ isEditing ? '編輯條目' : '新增條目' }}</h2>
              <p class="text-xs text-gray-500">
                {{ isEditing ? '修改已選條目；成功後會同步更新本地列表與詳情。' : '建立新條目，並沿用當前 project scope。' }}
              </p>
            </div>
            <div class="flex gap-2">
              <button
                v-if="isEditing"
                type="button"
                class="rounded-md border border-gray-300 px-3 py-2 text-sm text-gray-700"
                @click="startCreate"
              >
                切換成新增
              </button>
              <button
                v-if="isEditing && store.selectedEntity?.id != null"
                type="button"
                class="rounded-md border border-red-300 px-3 py-2 text-sm text-red-600"
                :disabled="store.deletingId != null"
                @click="handleDelete"
              >
                {{ store.deletingId != null ? '刪除中...' : '刪除條目' }}
              </button>
            </div>
          </div>

          <div v-if="store.mutationSuccess" class="rounded-lg border border-emerald-200 bg-emerald-50 px-3 py-2 text-sm text-emerald-700">
            {{ store.mutationSuccess }}
          </div>
          <div v-if="store.mutationError" class="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-600">
            {{ store.mutationError }}
          </div>
          <div v-if="formError" class="rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-700">
            {{ formError }}
          </div>
          <div v-if="isEditing && !form.entityType.trim()" class="rounded-lg border border-amber-200 bg-amber-50 px-3 py-2 text-sm text-amber-700">
            這筆舊資料目前沒有 entity type。你可以瀏覽它，但要重新儲存前必須補上一個實際類型。
          </div>

          <form class="space-y-4" @submit.prevent="handleSubmit">
            <div class="grid md:grid-cols-2 gap-4">
              <label class="block text-sm text-gray-700 space-y-1">
                <span class="font-medium">名稱</span>
                <input
                  v-model="form.name"
                  type="text"
                  class="w-full border border-gray-300 rounded px-3 py-2 text-sm"
                  placeholder="例如：浮雲山界、赤霄宗、李青雲"
                />
              </label>

              <label class="block text-sm text-gray-700 space-y-1">
                <span class="font-medium">Entity Type</span>
                <input
                  v-model="form.entityType"
                  list="worldbook-entity-types"
                  type="text"
                  class="w-full border border-gray-300 rounded px-3 py-2 text-sm"
                  placeholder="例如：character、faction、world、region"
                />
              </label>
            </div>

            <label class="block text-sm text-gray-700 space-y-1">
              <span class="font-medium">摘要</span>
              <textarea
                v-model="form.summary"
                rows="4"
                class="w-full border border-gray-300 rounded px-3 py-2 text-sm"
                placeholder="簡述這個條目的定位、背景或作用"
              />
            </label>

            <div class="space-y-2">
              <label class="block text-sm text-gray-700 space-y-1">
                <span class="font-medium">標籤</span>
                <input
                  v-model="form.tagsInput"
                  type="text"
                  class="w-full border border-gray-300 rounded px-3 py-2 text-sm"
                  placeholder="以逗號分隔，例如：role:mentor, locale:arctic"
                />
              </label>
              <div class="flex flex-wrap gap-2" v-if="tagSuggestions.length">
                <button
                  v-for="tag in tagSuggestions"
                  :key="tag"
                  type="button"
                  class="rounded-full border px-2.5 py-1 text-xs"
                  :class="draftTags.includes(tag)
                    ? 'border-indigo-600 bg-indigo-50 text-indigo-700'
                    : 'border-gray-300 text-gray-600 hover:border-indigo-300 hover:text-indigo-700'"
                  @click="toggleDraftTag(tag)"
                >
                  {{ tag }}
                </button>
              </div>
              <div class="text-xs text-gray-500">
                實際寫入仍是 flat tags[]；這裡的 chips 只是方便編輯，不代表有 taxonomy family。
              </div>
            </div>

            <div class="flex flex-wrap items-center gap-2">
              <button
                type="submit"
                class="rounded-md bg-indigo-600 px-4 py-2 text-sm text-white"
                :disabled="store.saving"
              >
                {{ store.saving ? '儲存中...' : isEditing ? '儲存變更' : '建立條目' }}
              </button>
              <button
                type="button"
                class="rounded-md border border-gray-300 px-4 py-2 text-sm text-gray-700"
                @click="resetEditor"
              >
                重設
              </button>
            </div>
          </form>
        </section>

        <section class="bg-white shadow rounded-lg p-4 border border-gray-200 space-y-3">
          <div class="flex items-center justify-between gap-3">
            <div>
              <h2 class="text-lg font-semibold text-gray-800">世界書詳情</h2>
              <p class="text-xs text-gray-500">保留現有 detail/context 與 RAG auto-seed 行為。</p>
            </div>
            <span v-if="store.contextLoading" class="text-xs text-gray-500">載入詳情中...</span>
          </div>

          <p v-if="!store.selectedEntity" class="text-sm text-gray-400">
            從左側瀏覽樹選擇條目，即可查看詳情並自動觸發 RAG 快查。
          </p>
          <template v-else>
            <div class="rounded-lg border border-gray-200 bg-gray-50 p-3">
              <div class="text-sm font-medium text-gray-800">
                {{ detailEntity?.name || '未命名' }}
                <span class="ml-2 text-xs text-gray-500">[{{ displayTypeLabel(detailEntity?.entity_type) }}]</span>
              </div>
              <p class="mt-2 whitespace-pre-line text-sm text-gray-700">{{ detailEntity?.summary || '暫無摘要' }}</p>
              <div class="mt-2 flex flex-wrap gap-1" v-if="detailTags.length">
                <span
                  v-for="tag in detailTags"
                  :key="tag"
                  class="rounded-full bg-white px-2 py-0.5 text-[11px] text-gray-600"
                >
                  {{ tag }}
                </span>
              </div>
              <p v-else class="mt-2 text-xs text-gray-500">此條目目前沒有標籤。</p>
            </div>

            <div v-if="store.contextError" class="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-600">
              {{ store.contextError }}
            </div>
            <div v-else-if="store.contextLoading" class="text-sm text-gray-500">
              正在載入最近筆記與相關 RAG 片段...
            </div>
            <div v-else-if="store.entityContext" class="grid md:grid-cols-2 gap-4">
              <div class="rounded-lg border border-gray-200 p-3">
                <h3 class="text-sm font-semibold text-gray-800">最近筆記</h3>
                <p v-if="!store.entityContext.recent_notes.length" class="mt-2 text-xs text-gray-500">暫無資料</p>
                <ul v-else class="mt-2 list-disc list-inside space-y-1 text-sm text-gray-700">
                  <li v-for="(note, idx) in store.entityContext.recent_notes" :key="idx">{{ note }}</li>
                </ul>
              </div>
              <div class="rounded-lg border border-gray-200 p-3">
                <h3 class="text-sm font-semibold text-gray-800">相關 RAG 片段</h3>
                <p v-if="!store.entityContext.related_rag_snippets.length" class="mt-2 text-xs text-gray-500">暫無資料</p>
                <ul v-else class="mt-2 list-disc list-inside space-y-1 text-sm text-gray-700">
                  <li v-for="(snip, idx) in store.entityContext.related_rag_snippets" :key="idx">{{ snip }}</li>
                </ul>
              </div>
            </div>
            <p v-else class="text-sm text-gray-500">
              已選取條目，但尚未取得補充上下文資料。
            </p>
          </template>
        </section>
      </section>
    </div>

    <datalist id="worldbook-entity-types">
      <option v-for="entityType in entityTypeSuggestions" :key="entityType" :value="entityType" />
    </datalist>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useWorldbookStore, type WorldbookEntity, type WorldbookEntityMutationPayload } from '@/stores/worldbook'
import { useRagAdminStore } from '@/stores/ragAdminStore'
import { searchRAG, type RAGChunk, type RAGSearchResponse } from '@/api/rag'
import { globalAlert } from '@/composables/useAlert'

const DISPLAY_UNSPECIFIED_TYPE_KEY = '__UNSPECIFIED_TYPE__'
const DISPLAY_UNSPECIFIED_TYPE_LABEL = '未指定類型'

type BrowseBucket = 'all' | 'tagged' | 'untagged'

const route = useRoute()
const store = useWorldbookStore()
const ragAdminStore = useRagAdminStore()

const ragResults = ref<RAGChunk[]>([])
const ragLoading = ref(false)
const ragError = ref<string | null>(null)
const ragQuery = ref('')
const ragTopK = ref(5)

const selectedTypeKey = ref<string | null>(null)
const selectedBucket = ref<BrowseBucket>('all')
const selectedTagLeaf = ref<string | null>(null)

const formMode = ref<'create' | 'edit'>('create')
const formError = ref<string | null>(null)
const form = reactive({
  id: null as number | null,
  name: '',
  entityType: '',
  summary: '',
  tagsInput: '',
})

const routeProjectId = computed(() => (typeof route.query.project_id === 'string' ? route.query.project_id : null))
const totalChunks = computed(() =>
  ragAdminStore.corpus.reduce(
    (sum: number, d: { chunks_count?: number | null }) => sum + (d.chunks_count || 0),
    0,
  ),
)
const limitedResults = computed<RAGChunk[]>(() => ragResults.value.slice(0, 3))
const scopeDescription = computed(() => (store.activeProjectId ? `project_id=${store.activeProjectId}` : '全域世界書'))
const isEditing = computed(() => formMode.value === 'edit' && form.id != null)
const detailEntity = computed(() => store.entityContext?.entity ?? store.selectedEntity)
const detailTags = computed(() => (detailEntity.value ? normalizedEntityTags(detailEntity.value) : []))
const entityTypeSuggestions = computed(() =>
  Array.from(
    new Set(
      store.entities
        .map((entity) => entity.entity_type.trim())
        .filter((value) => value.length > 0),
    ),
  ).sort((left, right) => left.localeCompare(right, 'zh-Hant')),
)
const draftTags = computed(() => parseTags(form.tagsInput))
const tagSuggestions = computed(() =>
  Array.from(
    new Set(
      store.entities.flatMap((entity) => normalizedEntityTags(entity)),
    ),
  ).sort((left, right) => left.localeCompare(right, 'zh-Hant')),
)

const displayTypeKey = (entityType?: string | null) => {
  const trimmed = (entityType || '').trim()
  return trimmed || DISPLAY_UNSPECIFIED_TYPE_KEY
}

const displayTypeLabel = (entityType?: string | null) => {
  const trimmed = (entityType || '').trim()
  return trimmed || DISPLAY_UNSPECIFIED_TYPE_LABEL
}

const parseTags = (value: string) =>
  Array.from(
    new Set(
      value
        .split(/[\n,，]+/)
        .map((tag) => tag.trim())
        .filter(Boolean),
    ),
  )

const normalizedEntityTags = (entity: WorldbookEntity) =>
  Array.from(
    new Set((entity.tags ?? []).map((tag) => (typeof tag === 'string' ? tag.trim() : '')).filter(Boolean)),
  ).sort((left, right) => left.localeCompare(right, 'zh-Hant'))

const typeNodes = computed(() => {
  const counts = new Map<string, number>()
  store.entities.forEach((entity) => {
    const key = displayTypeKey(entity.entity_type)
    counts.set(key, (counts.get(key) ?? 0) + 1)
  })
  return Array.from(counts.entries())
    .map(([key, count]) => ({ key, count, label: key === DISPLAY_UNSPECIFIED_TYPE_KEY ? DISPLAY_UNSPECIFIED_TYPE_LABEL : key }))
    .sort((left, right) => left.label.localeCompare(right.label, 'zh-Hant'))
})

const selectedTypeEntities = computed(() => {
  if (!selectedTypeKey.value) return [] as WorldbookEntity[]
  return store.entities.filter((entity) => displayTypeKey(entity.entity_type) === selectedTypeKey.value)
})

const bucketOptions = computed(() => {
  const allCount = selectedTypeEntities.value.length
  const taggedCount = selectedTypeEntities.value.filter((entity) => normalizedEntityTags(entity).length > 0).length
  const untaggedCount = allCount - taggedCount
  return [
    { value: 'all' as const, label: '全部', count: allCount },
    { value: 'tagged' as const, label: '已標籤', count: taggedCount },
    { value: 'untagged' as const, label: '未分類', count: untaggedCount },
  ]
})

const tagLeafNodes = computed(() => {
  const counts = new Map<string, number>()
  selectedTypeEntities.value.forEach((entity) => {
    normalizedEntityTags(entity).forEach((tag) => {
      counts.set(tag, (counts.get(tag) ?? 0) + 1)
    })
  })
  return Array.from(counts.entries())
    .map(([value, count]) => ({ value, count }))
    .sort((left, right) => right.count - left.count || left.value.localeCompare(right.value, 'zh-Hant'))
})

const filteredEntities = computed(() => {
  let rows = [...selectedTypeEntities.value]
  if (selectedBucket.value === 'tagged') {
    rows = rows.filter((entity) => normalizedEntityTags(entity).length > 0)
    if (selectedTagLeaf.value) {
      rows = rows.filter((entity) => normalizedEntityTags(entity).includes(selectedTagLeaf.value as string))
    }
  }
  if (selectedBucket.value === 'untagged') {
    rows = rows.filter((entity) => normalizedEntityTags(entity).length === 0)
  }
  return rows.sort((left, right) => left.name.localeCompare(right.name, 'zh-Hant'))
})

const currentTreeSummary = computed(() => {
  const typeLabel = selectedTypeKey.value
    ? typeNodes.value.find((node) => node.key === selectedTypeKey.value)?.label ?? selectedTypeKey.value
    : '未選擇類型'
  const bucketLabel = bucketOptions.value.find((bucket) => bucket.value === selectedBucket.value)?.label ?? '全部'
  if (selectedBucket.value === 'tagged' && selectedTagLeaf.value) {
    return `${typeLabel} / ${bucketLabel} / ${selectedTagLeaf.value}`
  }
  return `${typeLabel} / ${bucketLabel}`
})

const onRagSearch = async () => {
  const q = ragQuery.value.trim()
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
  } catch (err: unknown) {
    const anyErr = err as { message?: string }
    ragError.value = anyErr?.message || '搜尋失敗'
    ragResults.value = []
  } finally {
    ragLoading.value = false
  }
}

const ensureTypeSelection = () => {
  if (!typeNodes.value.length) {
    selectedTypeKey.value = null
    selectedBucket.value = 'all'
    selectedTagLeaf.value = null
    return
  }
  if (!selectedTypeKey.value || !typeNodes.value.some((node) => node.key === selectedTypeKey.value)) {
    selectedTypeKey.value = typeNodes.value[0].key
  }
}

const ensureTagSelection = () => {
  if (selectedBucket.value !== 'tagged') {
    selectedTagLeaf.value = null
    return
  }
  if (!tagLeafNodes.value.length) {
    selectedTagLeaf.value = null
    return
  }
  if (!selectedTagLeaf.value || !tagLeafNodes.value.some((leaf) => leaf.value === selectedTagLeaf.value)) {
    selectedTagLeaf.value = tagLeafNodes.value[0].value
  }
}

const selectTypeNode = (key: string) => {
  selectedTypeKey.value = key
}

const focusEntityInTree = (entity: WorldbookEntity) => {
  selectedTypeKey.value = displayTypeKey(entity.entity_type)
  selectedBucket.value = 'all'
  selectedTagLeaf.value = null
}

const startCreate = () => {
  store.clearMutationFeedback()
  formError.value = null
  formMode.value = 'create'
  form.id = null
  form.name = ''
  form.entityType = selectedTypeKey.value && selectedTypeKey.value !== DISPLAY_UNSPECIFIED_TYPE_KEY ? selectedTypeKey.value : ''
  form.summary = ''
  form.tagsInput = ''
}

const startEditing = (entity: WorldbookEntity) => {
  store.clearMutationFeedback()
  formError.value = null
  formMode.value = 'edit'
  form.id = entity.id ?? null
  form.name = entity.name || ''
  form.entityType = entity.entity_type || ''
  form.summary = entity.summary || ''
  form.tagsInput = normalizedEntityTags(entity).join(', ')
}

const resetEditor = () => {
  if (store.selectedEntity) {
    startEditing(store.selectedEntity)
    return
  }
  startCreate()
}

const toggleDraftTag = (tag: string) => {
  const nextTags = parseTags(form.tagsInput)
  if (nextTags.includes(tag)) {
    form.tagsInput = nextTags.filter((item) => item !== tag).join(', ')
    return
  }
  form.tagsInput = [...nextTags, tag].join(', ')
}

const isSelectedEntity = (entity: WorldbookEntity) => {
  if (!store.selectedEntity) return false
  if (store.selectedEntity.id != null && entity.id != null) return store.selectedEntity.id === entity.id
  return store.selectedEntity.name === entity.name && store.selectedEntity.entity_type === entity.entity_type
}

const handleSubmit = async () => {
  formError.value = null
  const name = form.name.trim()
  const entityType = form.entityType.trim()
  if (!name) {
    formError.value = '請輸入名稱'
    return
  }
  if (!entityType || entityType === DISPLAY_UNSPECIFIED_TYPE_LABEL) {
    formError.value = '請提供有效的 entity type；顯示用的「未指定類型」不可作為寫入值'
    return
  }

  const payload: WorldbookEntityMutationPayload = {
    name,
    entity_type: entityType,
    summary: form.summary.trim() ? form.summary.trim() : null,
    tags: draftTags.value.length ? draftTags.value : null,
  }

  const saved = isEditing.value && form.id != null
    ? await store.updateEntity(form.id, payload)
    : await store.createEntity(payload)

  if (!saved) return

  focusEntityInTree(saved)
  startEditing(saved)
}

const handleDelete = async () => {
  const target = store.selectedEntity
  if (!target?.id) return
  const confirmed = await globalAlert.showConfirm(`確定要刪除「${target.name || '未命名條目'}」嗎？`, '刪除確認')
  if (!confirmed) return
  const ok = await store.deleteEntity(target.id)
  if (!ok) return
  startCreate()
}

const onEntityClick = async (entity: WorldbookEntity) => {
  focusEntityInTree(entity)
  startEditing(entity)
  store.selectEntity(entity)
  ragQuery.value = `${entity.name || ''} ${entity.entity_type || ''}`.trim()
  await onRagSearch()
  if (entity.id != null) {
    await store.fetchEntityContext(entity.id)
  }
}

const loadWorldbook = async (projectId = routeProjectId.value) => {
  await store.fetchEntities(projectId)
}

watch(
  routeProjectId,
  async (projectId) => {
    await loadWorldbook(projectId)
    if (!store.selectedEntity) {
      startCreate()
    }
  },
  { immediate: true },
)

watch(
  () => typeNodes.value.map((node) => `${node.key}:${node.count}`).join('|'),
  () => {
    ensureTypeSelection()
    if (!store.selectedEntity && formMode.value === 'create' && !form.entityType.trim() && selectedTypeKey.value && selectedTypeKey.value !== DISPLAY_UNSPECIFIED_TYPE_KEY) {
      form.entityType = selectedTypeKey.value
    }
  },
  { immediate: true },
)

watch(
  [selectedTypeKey, selectedBucket, () => tagLeafNodes.value.map((leaf) => `${leaf.value}:${leaf.count}`).join('|')],
  () => {
    ensureTagSelection()
  },
  { immediate: true },
)

onMounted(() => {
  ragAdminStore.loadCorpus()
})
</script>
