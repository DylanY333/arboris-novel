<template>
  <div class="p-6 space-y-5">
    <div class="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="text-2xl font-semibold text-gray-900">RAG Debug Panel v3</h1>
        <p class="text-sm text-gray-600">Hybrid 檢索 trace｜向量 / 關鍵詞 / 排名原因</p>
      </div>
      <div class="text-xs text-gray-500">
        backend: {{ debugInfo?.backend ?? 'sqlite' }} · hits: {{ debugInfo?.hit_count ?? results.length }}
        <span v-if="debugInfo?.elapsed_ms"> · {{ debugInfo.elapsed_ms.toFixed(2) }} ms</span>
      </div>
    </div>

    <div class="grid grid-cols-1 xl:grid-cols-4 gap-4 items-start">
      <!-- Left: query + selectors -->
      <div class="space-y-3">
        <div class="bg-white border border-gray-200 rounded-lg shadow-sm p-4 space-y-3">
          <div class="flex items-center justify-between">
            <div>
              <div class="text-sm font-semibold text-gray-800">Trace Query</div>
              <p class="text-xs text-gray-500">Query / project / novel / topN</p>
            </div>
            <button
              class="px-3 py-1.5 text-xs rounded-md bg-indigo-600 text-white hover:bg-indigo-700 disabled:opacity-50"
              :disabled="loading || !query.trim()"
              @click="runSearch"
            >
              {{ loading ? '搜尋中...' : 'Run Trace' }}
            </button>
          </div>
          <label class="flex flex-col gap-1 text-sm text-gray-700">
            <span>Query</span>
            <textarea
              v-model="query"
              rows="3"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
              placeholder="例如：靈根 飛升 突破"
              @keyup.enter.exact.prevent="runSearch"
            ></textarea>
          </label>
          <div class="grid grid-cols-2 gap-3">
            <label class="flex flex-col gap-1 text-sm text-gray-700">
              <span>Project</span>
              <input
                v-model="projectId"
                type="text"
                class="border border-gray-300 rounded-md px-3 py-2 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                placeholder="default / demo"
              />
            </label>
            <label class="flex flex-col gap-1 text-sm text-gray-700">
              <span>Novel</span>
              <input
                v-model="novelId"
                type="text"
                class="border border-gray-300 rounded-md px-3 py-2 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                placeholder="novel-id (可選)"
              />
            </label>
            <label class="flex flex-col gap-1 text-sm text-gray-700">
              <span>Top N</span>
              <input
                v-model.number="topN"
                type="number"
                min="1"
                class="border border-gray-300 rounded-md px-3 py-2 text-sm focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
              />
            </label>
          </div>
          <div class="text-xs text-red-500 min-h-[1rem]">
            {{ error || '' }}
          </div>
          <div class="text-xs text-gray-500">
            hybrid: {{ selectedExplain?.hybrid_formula ?? '—' }}
          </div>
        </div>
      </div>

      <!-- Center: ranked list -->
      <div class="xl:col-span-2 space-y-3">
        <div class="bg-white border border-gray-200 rounded-lg shadow-sm">
          <div class="flex items-center justify-between px-4 py-3 border-b border-gray-200">
            <div class="text-sm font-semibold text-gray-800">Ranked results</div>
            <div class="text-xs text-gray-500">
              {{ results.length ? `共 ${results.length} 筆` : '等待查詢...' }}
            </div>
          </div>
          <div class="divide-y divide-gray-100">
            <div
              v-for="item in results"
              :key="`trace-${item.rank}-${item.doc_id}`"
              class="p-4 cursor-pointer transition-colors"
              :class="selectedResult?.rank === item.rank ? 'bg-indigo-50 border-l-4 border-indigo-500' : 'hover:bg-gray-50'"
              @click="selectRank(item.rank)"
            >
              <div class="flex items-start justify-between gap-3">
                <div>
                  <div class="text-sm font-semibold text-gray-900">
                    #{{ item.rank }} · {{ item.doc_id }}
                  </div>
                  <div class="text-xs text-gray-500">chunk {{ item.chunk_id ?? '—' }}</div>
                </div>
                <div class="flex items-center gap-3 text-xs text-gray-700">
                  <span class="px-2 py-1 rounded bg-indigo-100 text-indigo-700">
                    hybrid {{ formatScore(item.hybrid_score ?? item.vector_score) }}
                  </span>
                  <span class="px-2 py-1 rounded bg-slate-100 text-slate-700">vec {{ formatScore(item.vector_score) }}</span>
                  <span class="px-2 py-1 rounded bg-amber-100 text-amber-800">
                    kw {{ formatScore(item.keyword_score) }}
                  </span>
                </div>
              </div>
              <p class="mt-2 text-sm text-gray-800 leading-relaxed">
                {{ snippet(item.content) }}
              </p>
              <div class="mt-2 text-xs text-gray-500 break-words">
                metadata keys: {{ Object.keys(item.metadata || {}).slice(0, 4).join(', ') || '—' }}
              </div>
            </div>
            <div v-if="!results.length && !loading" class="p-6 text-center text-sm text-gray-400">
              尚無結果，輸入查詢後按下 Run Trace。
            </div>
            <div v-if="loading" class="p-6 text-center text-sm text-gray-500">搜尋中...</div>
          </div>
        </div>
      </div>

      <!-- Right: inspector -->
      <div class="space-y-3">
        <div class="bg-white border border-gray-200 rounded-lg shadow-sm p-4 space-y-3">
          <div class="flex items-center justify-between">
            <div class="text-sm font-semibold text-gray-800">Hybrid Score Inspector</div>
            <div class="text-xs text-gray-500">
              doc: {{ selectedResult?.doc_id ?? '—' }}
            </div>
          </div>
          <div v-if="selectedResult" class="space-y-3">
            <div class="grid grid-cols-2 gap-2 text-xs text-gray-600">
              <div>chunk: {{ selectedResult.chunk_id ?? '—' }}</div>
              <div>rank: {{ selectedResult.rank }}</div>
              <div>hybrid: {{ formatScore(selectedResult.hybrid_score ?? selectedResult.vector_score) }}</div>
              <div>vector: {{ formatScore(selectedResult.vector_score) }}</div>
              <div>keyword: {{ formatScore(selectedResult.keyword_score) }}</div>
            </div>
            <div class="space-y-2">
              <div class="text-xs font-semibold text-gray-700">Score bars</div>
              <div class="space-y-1">
                <div class="flex items-center justify-between text-xs">
                  <span>Hybrid</span>
                  <span>{{ scoreBars.hybrid.toFixed(1) }}%</span>
                </div>
                <div class="w-full h-2 bg-gray-100 rounded">
                  <div class="h-full bg-indigo-500 rounded" :style="{ width: `${scoreBars.hybrid}%` }"></div>
                </div>
              </div>
              <div class="space-y-1">
                <div class="flex items-center justify-between text-xs">
                  <span>Vector</span>
                  <span>{{ scoreBars.vector.toFixed(1) }}%</span>
                </div>
                <div class="w-full h-2 bg-gray-100 rounded">
                  <div class="h-full bg-slate-500 rounded" :style="{ width: `${scoreBars.vector}%` }"></div>
                </div>
              </div>
              <div class="space-y-1">
                <div class="flex items-center justify-between text-xs">
                  <span>Keyword</span>
                  <span>{{ scoreBars.keyword.toFixed(1) }}%</span>
                </div>
                <div class="w-full h-2 bg-gray-100 rounded">
                  <div class="h-full bg-amber-500 rounded" :style="{ width: `${scoreBars.keyword}%` }"></div>
                </div>
              </div>
            </div>
            <div class="space-y-2 text-xs text-gray-700">
              <div class="font-semibold text-gray-800">Explain</div>
              <p>vector: {{ selectedExplain?.vector_reason ?? '—' }}</p>
              <p>keyword: {{ selectedExplain?.keyword_reason ?? '—' }}</p>
              <p>formula: {{ selectedExplain?.hybrid_formula ?? '—' }}</p>
              <p>ranked: {{ selectedExplain?.why_ranked_here ?? '—' }}</p>
            </div>
          </div>
          <div v-else class="text-sm text-gray-400">尚未選擇結果</div>
        </div>
      </div>
    </div>

    <!-- Bottom: JSON -->
    <div class="bg-white border border-gray-200 rounded-lg shadow-sm p-4 space-y-2">
      <div class="flex items-center justify-between">
        <div class="text-sm font-semibold text-gray-800">Chunk Trace JSON</div>
        <div class="text-xs text-gray-500">
          query: {{ debugInfo?.query ?? '—' }} · project: {{ (debugInfo?.project_id ?? projectId) || 'default' }}
        </div>
      </div>
      <pre class="bg-gray-50 border border-gray-200 rounded-md p-3 text-xs text-gray-800 overflow-auto whitespace-pre-wrap">
{{ traceJson }}</pre>
    </div>
  </div>
</template>

<script setup lang="ts">
import { storeToRefs } from 'pinia'
import { useRagDebugTraceStore } from '@/stores/ragDebugStore'

const traceStore = useRagDebugTraceStore()
const {
  query,
  projectId,
  novelId,
  topN,
  loading,
  error,
  results,
  selectedResult,
  selectedExplain,
  scoreBars,
  debugInfo,
  traceJson,
} = storeToRefs(traceStore)

const runSearch = () => traceStore.runTraceSearch()
const selectRank = (rank: number) => traceStore.selectRank(rank)

const formatScore = (val?: number | null) => (typeof val === 'number' ? val.toFixed(4) : '—')
const snippet = (text?: string | null) => {
  const normalized = (text || '').replace(/\s+/g, ' ').trim()
  if (!normalized) return '—'
  return normalized.length > 160 ? `${normalized.slice(0, 160)}…` : normalized
}
</script>
