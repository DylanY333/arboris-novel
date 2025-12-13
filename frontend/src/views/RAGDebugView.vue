<template>
  <div class="p-6 space-y-6">
    <div class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-gray-800">RAG Debug v2.1</h1>
        <p class="text-sm text-gray-500">向量命中、分數、metadata 與原始 JSON。</p>
      </div>
      <button
        class="px-3 py-2 text-sm border border-gray-300 rounded-md text-gray-700 bg-white hover:bg-gray-50"
        @click="goBackToWritingDesk"
      >
        回到 Writing Desk
      </button>
    </div>

    <div class="bg-white shadow rounded-lg border border-gray-200 p-4 space-y-3">
      <div class="flex items-center justify-between">
        <div>
          <h2 class="text-lg font-semibold text-gray-800">索引分區</h2>
          <p class="text-sm text-gray-500">所有分頁共用同一 project / novel 分區。</p>
        </div>
        <button
          class="px-3 py-2 text-sm border border-gray-300 rounded-md bg-white hover:bg-gray-50 text-gray-700"
          @click="applyPartition"
        >
          套用 / 重新整理
        </button>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-3">
        <label class="flex flex-col text-sm gap-1">
          <span class="text-gray-700">Project ID（必填建議）</span>
          <input
            v-model="currentProjectId"
            type="text"
            class="border border-gray-300 rounded-md px-3 py-2 text-sm"
            placeholder="default / demo"
          />
        </label>
        <label class="flex flex-col text-sm gap-1">
          <span class="text-gray-700">Novel ID（可選）</span>
          <input
            v-model="currentNovelId"
            type="text"
            class="border border-gray-300 rounded-md px-3 py-2 text-sm"
            placeholder="novel-uuid"
          />
        </label>
      </div>
      <div class="text-xs text-gray-500">切換分區後會同步 Health / Index Summary，並以新的分區進行搜尋與索引瀏覽。</div>
    </div>

    <div class="flex gap-2 border-b border-gray-200">
      <button
        v-for="tab in tabs"
        :key="tab.value"
        class="px-3 py-2 text-sm font-medium"
        :class="activeTab === tab.value ? 'text-indigo-600 border-b-2 border-indigo-600' : 'text-gray-600 hover:text-gray-800'"
        @click="activeTab = tab.value"
      >
        {{ tab.label }}
      </button>
    </div>

    <!-- Health Tab -->
    <div v-if="activeTab === 'health'" class="space-y-4">
      <div class="bg-white shadow rounded-lg p-4 border border-gray-200 space-y-3">
        <div class="flex items-center justify-between">
          <h2 class="text-lg font-semibold text-gray-800">健康檢查</h2>
          <button
            class="px-3 py-2 text-sm border border-gray-300 rounded-md bg-white hover:bg-gray-50 text-gray-700 disabled:opacity-50"
            :disabled="loadingHealth"
            @click="loadHealth"
          >
            重新整理
          </button>
        </div>
        <div v-if="loadingHealth" class="text-sm text-gray-500">讀取中...</div>
        <div v-else-if="error" class="text-sm text-red-500">{{ error }}</div>
        <div v-else-if="health" class="text-sm text-gray-800 space-y-1">
          <div>
            啟用狀態：
            <span :class="health.enabled ? 'text-emerald-600' : 'text-red-500'">
              {{ health.enabled ? '啟用' : '未啟用' }}
            </span>
          </div>
          <div>後端：{{ health.backend || '未知' }}</div>
          <div>向量行數：{{ health.vector_index_rows ?? '—' }}</div>
          <div v-if="health.path">路徑：{{ health.path }}</div>
          <div v-if="health.error" class="text-red-500">錯誤：{{ health.error }}</div>
        </div>
        <div v-else class="text-sm text-gray-500">尚無健康資訊，請點擊重新整理。</div>
      </div>
    </div>

    <!-- Search Tab -->
    <div v-else-if="activeTab === 'search'" class="space-y-6">
      <div class="bg-white shadow rounded-lg p-4 border border-gray-200 space-y-3">
        <div class="grid grid-cols-1 md:grid-cols-5 gap-3 items-end">
          <label class="flex flex-col text-sm gap-1 md:col-span-2">
            <span class="text-gray-700">Query</span>
            <input
              v-model="query"
              type="text"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
              placeholder="例如：靈根 飛升 / 996 裁員"
              @keyup.enter="onSearch"
            />
          </label>
          <label class="flex flex-col text-sm gap-1">
            <span class="text-gray-700">Project ID（可選）</span>
            <input
              v-model="projectId"
              type="text"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
              placeholder="demo"
            />
          </label>
          <label class="flex flex-col text-sm gap-1">
            <span class="text-gray-700">Novel ID（可選）</span>
            <input
              v-model="novelId"
              type="text"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
              placeholder="novel-uuid"
            />
          </label>
          <div class="grid grid-cols-2 gap-3">
            <label class="flex flex-col text-sm gap-1">
              <span class="text-gray-700">Top K</span>
              <input
                v-model.number="topK"
                type="number"
                min="1"
                class="border border-gray-300 rounded-md px-2 py-2 text-sm"
              />
            </label>
            <label class="flex flex-col text-sm gap-1">
              <span class="text-gray-700">Min Score</span>
              <input
                v-model.number="minScore"
                type="number"
                step="0.01"
                min="0"
                max="1"
                class="border border-gray-300 rounded-md px-2 py-2 text-sm"
              />
            </label>
          </div>
        </div>
        <div class="flex flex-wrap items-center gap-3 text-sm">
          <button
            class="px-3 py-2 bg-indigo-600 text-white rounded-md text-sm disabled:opacity-50"
            :disabled="loading || !query.trim()"
            @click="onSearch"
          >
            {{ loading ? '搜尋中...' : '搜尋' }}
          </button>
          <span v-if="searchTabDebugInfo" class="text-xs text-gray-600">
            backend: {{ searchTabDebugInfo.backend ?? 'unknown' }} · hits: {{ searchTabDebugInfo.hit_count ?? hits.length }}
          </span>
          <span v-if="!loading && hits.length" class="text-xs text-gray-600">命中：{{ hits.length }}</span>
          <span v-if="error" class="text-xs text-red-500">{{ error }}</span>
        </div>
      </div>

      <div class="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div class="lg:col-span-2 space-y-3">
          <div class="bg-white shadow rounded-lg border border-gray-200 px-4 py-2 flex flex-wrap items-center justify-between text-xs text-gray-600">
            <div>共 {{ total }} 筆 · 每頁 {{ pageSize }} · 第 {{ page }} / {{ totalPages }} 頁</div>
            <div class="flex items-center gap-2">
              <button
                class="px-2 py-1 border border-gray-300 rounded-md bg-white hover:bg-gray-50 disabled:opacity-50"
                :disabled="page <= 1 || loading"
                @click="goPrevPage"
              >
                上一頁
              </button>
              <button
                class="px-2 py-1 border border-gray-300 rounded-md bg-white hover:bg-gray-50 disabled:opacity-50"
                :disabled="!canNextPage || loading"
                @click="goNextPage"
              >
                下一頁
              </button>
            </div>
          </div>
          <div class="bg-white shadow rounded-lg border border-gray-200">
            <div class="px-4 py-3 border-b border-gray-200 flex items-center justify-between">
              <div class="text-sm font-semibold text-gray-700">Hits</div>
              <div class="text-xs text-gray-500">點擊列可查看細節</div>
            </div>
            <div class="overflow-x-auto">
              <table class="min-w-full text-sm">
                <thead class="bg-gray-50 text-gray-600">
                  <tr>
                    <th class="px-3 py-2 text-left font-medium">#</th>
                    <th class="px-3 py-2 text-left font-medium">document_id</th>
                    <th class="px-3 py-2 text-left font-medium">chunk</th>
                    <th class="px-3 py-2 text-left font-medium">hybrid/score</th>
                    <th class="px-3 py-2 text-left font-medium">vector</th>
                    <th class="px-3 py-2 text-left font-medium">keyword</th>
                    <th class="px-3 py-2 text-left font-medium">snippet</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="(hit, idx) in hits"
                    :key="hitKey(hit, idx)"
                    class="border-t hover:bg-indigo-50 cursor-pointer"
                    :class="selectedHit && hitKey(selectedHit) === hitKey(hit, idx) ? 'bg-indigo-50' : ''"
                    @click="onSelectHit(hit)"
                  >
                    <td class="px-3 py-2 text-xs text-gray-500">{{ idx + 1 }}</td>
                    <td class="px-3 py-2 text-xs text-gray-800">
                      <div class="truncate max-w-[180px]">{{ hit.doc_id || hit.document_id || hit.id || '未知' }}</div>
                    </td>
                    <td class="px-3 py-2 text-xs text-gray-700">{{ hit.chunk_index ?? hit.chunk_id ?? '—' }}</td>
                    <td class="px-3 py-2 text-xs text-gray-700">
                      {{ formatScore(hit.hybrid_score ?? hit.score ?? hit.scores?.hybrid_score) }}
                    </td>
                    <td class="px-3 py-2 text-xs text-gray-700">{{ formatScore(hit.vector_score) }}</td>
                    <td class="px-3 py-2 text-xs text-gray-700">{{ formatScore(hit.keyword_score) }}</td>
                    <td class="px-3 py-2 text-xs text-gray-700">
                      <!-- TODO: remove legacy text fallback once all clients read content directly -->
                      <div class="truncate max-w-[240px]">{{ snippet(hit.content || hit.text) }}</div>
                    </td>
                  </tr>
                  <tr v-if="!hits.length && !loading">
                    <td colspan="7" class="px-3 py-6 text-center text-sm text-gray-400">尚無搜尋結果</td>
                  </tr>
                  <tr v-if="loading">
                    <td colspan="7" class="px-3 py-6 text-center text-sm text-gray-500">搜尋中...</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <div class="space-y-3">
          <div class="bg-white shadow rounded-lg border border-gray-200">
            <div class="px-4 py-3 border-b border-gray-200 flex items-center justify-between">
              <div class="text-sm font-semibold text-gray-700">Hit 詳情</div>
              <div v-if="selectedHit" class="text-xs text-gray-500">
                doc: {{ selectedHit.doc_id || selectedHit.document_id || selectedHit.id }} ｜ chunk: {{ selectedHit.chunk_index ?? selectedHit.chunk_id ?? '—' }}
              </div>
            </div>
            <div class="p-4 space-y-3 text-sm text-gray-800">
              <div v-if="!selectedHit" class="text-gray-400 text-sm">點擊左側列表查看詳細內容</div>
              <template v-else>
                <div class="grid grid-cols-2 gap-2 text-xs text-gray-600">
                  <div>hybrid: {{ formatScore(selectedHit.hybrid_score ?? selectedHit.score) }}</div>
                  <div>vector: {{ formatScore(selectedHit.vector_score) }}</div>
                  <div>keyword: {{ formatScore(selectedHit.keyword_score) }}</div>
                  <div>chunk: {{ selectedHit.chunk_index ?? selectedHit.chunk_id ?? '—' }}</div>
                  <div>document_id: {{ selectedHit.doc_id || selectedHit.document_id || selectedHit.id || '未知' }}</div>
                </div>
                <div>
                  <div class="text-xs font-semibold text-gray-600 mb-1">Text</div>
                  <p class="text-sm whitespace-pre-wrap leading-relaxed">
                    {{ selectedHit.content ?? selectedHit.text }}
                  </p>
                </div>
                <div>
                  <div class="text-xs font-semibold text-gray-600 mb-1">Metadata</div>
                  <pre class="bg-gray-50 border border-gray-200 rounded p-2 text-xs overflow-auto whitespace-pre-wrap">
{{ prettyJson(selectedHit.metadata) }}</pre>
                </div>
              </template>
            </div>
          </div>
        </div>
      </div>

      <div class="bg-white shadow rounded-lg border border-gray-200">
        <details open class="p-4 space-y-2">
          <summary class="cursor-pointer text-sm font-semibold text-gray-700 select-none">Raw JSON</summary>
          <pre class="bg-gray-50 border border-gray-200 rounded p-3 text-xs overflow-auto whitespace-pre-wrap">
{{ prettyJson(rawResponse) }}</pre>
        </details>
      </div>
    </div>

    <!-- Search Debug Tab -->
    <div v-else-if="activeTab === 'searchDebug'" class="space-y-6">
      <div class="bg-white shadow rounded-lg p-4 border border-gray-200 space-y-3">
        <div class="grid grid-cols-1 md:grid-cols-5 gap-3 items-end">
          <label class="flex flex-col text-sm gap-1 md:col-span-2">
            <span class="text-gray-700">Query</span>
            <input
              v-model="debugQuery"
              type="text"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
              placeholder="例如：修仙 仙門 逆襲"
              @keyup.enter="runSearchDebug"
            />
          </label>
          <label class="flex flex-col text-sm gap-1">
            <span class="text-gray-700">Project ID（可選）</span>
            <input
              v-model="debugProjectId"
              type="text"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
              placeholder="default"
            />
          </label>
          <label class="flex flex-col text-sm gap-1">
            <span class="text-gray-700">Novel ID（可選）</span>
            <input
              v-model="debugNovelId"
              type="text"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
              placeholder="novel-uuid"
            />
          </label>
          <div class="grid grid-cols-2 gap-3">
            <label class="flex flex-col text-sm gap-1">
              <span class="text-gray-700">Top K</span>
              <input
                v-model.number="debugTopK"
                type="number"
                min="1"
                class="border border-gray-300 rounded-md px-2 py-2 text-sm"
              />
            </label>
            <label class="flex flex-col text-sm gap-1">
              <span class="text-gray-700">Min Score</span>
              <input
                v-model.number="debugMinScore"
                type="number"
                step="0.01"
                min="0"
                max="1"
                class="border border-gray-300 rounded-md px-2 py-2 text-sm"
              />
            </label>
          </div>
        </div>
        <div class="flex flex-wrap items-center gap-3 text-sm">
          <button
            class="px-3 py-2 bg-indigo-600 text-white rounded-md text-sm disabled:opacity-50"
            :disabled="debugLoading || !debugQuery.trim()"
            @click="runSearchDebug"
          >
            {{ debugLoading ? '搜尋中...' : '執行 Debug Search' }}
          </button>
          <span v-if="debugInfo" class="text-xs text-gray-600">
            backend: {{ debugInfo.backend ?? 'unknown' }} · hits: {{ debugInfo.hit_count ?? debugHits.length }}
            <span v-if="debugInfo.alpha !== undefined && debugInfo.beta !== undefined">
              · alpha: {{ formatScore(debugInfo.alpha) }} beta: {{ formatScore(debugInfo.beta) }}
            </span>
          </span>
          <span v-if="debugError" class="text-xs text-red-500">{{ debugError }}</span>
        </div>
      </div>

      <div class="bg-white shadow rounded-lg border border-gray-200 px-4 py-2 flex flex-wrap items-center justify-between text-xs text-gray-600">
        <div>共 {{ debugTotal }} 筆 · 每頁 {{ debugPageSize }} · 第 {{ debugPage }} / {{ debugTotalPages }} 頁</div>
        <div class="flex items-center gap-2">
          <button
            class="px-2 py-1 border border-gray-300 rounded-md bg-white hover:bg-gray-50 disabled:opacity-50"
            :disabled="debugPage <= 1 || debugLoading"
            @click="goPrevDebugPage"
          >
            上一頁
          </button>
          <button
            class="px-2 py-1 border border-gray-300 rounded-md bg-white hover:bg-gray-50 disabled:opacity-50"
            :disabled="!canNextDebugPage || debugLoading"
            @click="goNextDebugPage"
          >
            下一頁
          </button>
        </div>
      </div>

      <div class="grid grid-cols-1 xl:grid-cols-5 gap-4">
        <div class="xl:col-span-3 space-y-3">
          <div class="bg-white shadow rounded-lg border border-gray-200">
            <div class="px-4 py-3 border-b border-gray-200 flex items-center justify-between">
              <div class="text-sm font-semibold text-gray-700">Hits (Debug)</div>
              <div class="text-xs text-gray-500">
                點擊列以查看得分拆解與高亮內容。
              </div>
            </div>
            <div class="overflow-x-auto">
              <table class="min-w-full text-sm">
                <thead class="bg-gray-50 text-gray-600">
                  <tr>
                    <th class="px-3 py-2 text-left font-medium">#</th>
                    <th class="px-3 py-2 text-left font-medium">doc_id</th>
                    <th class="px-3 py-2 text-left font-medium">chunk</th>
                    <th class="px-3 py-2 text-left font-medium">vector</th>
                    <th class="px-3 py-2 text-left font-medium">keyword</th>
                    <th class="px-3 py-2 text-left font-medium">hybrid</th>
                  </tr>
                </thead>
                <tbody>
                  <tr
                    v-for="(hit, idx) in debugHits"
                    :key="debugHitKey(hit, idx)"
                    class="border-t hover:bg-indigo-50 cursor-pointer"
                    :class="debugSelectedHit && debugHitKey(debugSelectedHit) === debugHitKey(hit, idx) ? 'bg-indigo-50' : ''"
                    @click="onSelectDebugHit(hit)"
                  >
                    <td class="px-3 py-2 text-xs text-gray-500">{{ idx + 1 }}</td>
                    <td class="px-3 py-2 text-xs text-gray-800">
                      <div class="truncate max-w-[180px]">{{ hit.doc_id || '未知' }}</div>
                    </td>
                    <td class="px-3 py-2 text-xs text-gray-700">{{ hit.chunk_index ?? hit.chunk_id ?? '—' }}</td>
                    <td class="px-3 py-2 text-xs text-gray-700">{{ formatScore(hit.vector_score) }}</td>
                    <td class="px-3 py-2 text-xs text-gray-700">{{ formatScore(hit.keyword_score) }}</td>
                    <td class="px-3 py-2 text-xs text-gray-700">{{ formatScore(hit.hybrid_score) }}</td>
                  </tr>
                  <tr v-if="!debugHits.length && !debugLoading">
                    <td colspan="6" class="px-3 py-6 text-center text-sm text-gray-400">尚無搜尋結果</td>
                  </tr>
                  <tr v-if="debugLoading">
                    <td colspan="6" class="px-3 py-6 text-center text-sm text-gray-500">搜尋中...</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <div class="xl:col-span-2 space-y-3">
          <div class="bg-white shadow rounded-lg border border-gray-200">
            <div class="px-4 py-3 border-b border-gray-200 flex items-center justify-between">
              <div class="text-sm font-semibold text-gray-700">Hit 詳情</div>
              <div v-if="debugSelectedHit" class="text-xs text-gray-500">
                doc: {{ debugSelectedHit.doc_id }} ｜ chunk: {{ debugSelectedHit.chunk_index ?? debugSelectedHit.chunk_id ?? '—' }}
              </div>
            </div>
            <div class="p-4 space-y-4 text-sm text-gray-800">
              <div v-if="!debugSelectedHit" class="text-gray-400 text-sm">點擊左側列表查看詳細內容</div>
              <template v-else>
                <div class="grid grid-cols-2 gap-2 text-xs text-gray-600">
                  <div>hybrid: {{ formatScore(debugSelectedHit.hybrid_score) }}</div>
                  <div>vector: {{ formatScore(debugSelectedHit.vector_score) }}</div>
                  <div>keyword: {{ formatScore(debugSelectedHit.keyword_score) }}</div>
                  <div>chunk: {{ debugSelectedHit.chunk_index ?? debugSelectedHit.chunk_id ?? '—' }}</div>
                  <div>doc_id: {{ debugSelectedHit.doc_id || '未知' }}</div>
                </div>

                <div class="space-y-2">
                  <div class="text-xs font-semibold text-gray-600">Score Breakdown</div>
                  <table v-if="debugScoreRows.length" class="min-w-full text-xs border border-gray-200 rounded">
                    <tbody>
                      <tr v-for="row in debugScoreRows" :key="row.label" class="border-b last:border-b-0">
                        <td class="px-3 py-2 font-semibold text-gray-700 w-32">{{ row.label }}</td>
                        <td class="px-3 py-2 text-gray-800">{{ row.value }}</td>
                      </tr>
                    </tbody>
                  </table>
                  <div v-else class="text-xs text-gray-500">無可用 score_breakdown。</div>
                </div>

                <div class="space-y-1">
                  <div class="text-xs font-semibold text-gray-600">Content（高亮 matched terms）</div>
                  <div
                    class="text-sm whitespace-pre-wrap leading-relaxed border border-gray-200 rounded p-3 bg-gray-50"
                    v-html="highlightedContent"
                  ></div>
                </div>

                <div class="space-y-1">
                  <div class="text-xs font-semibold text-gray-600">Matched terms</div>
                  <div v-if="matchedTerms && matchedTerms.length" class="flex flex-wrap gap-2 text-xs">
                    <span
                      v-for="term in matchedTerms"
                      :key="term.term"
                      class="px-2 py-1 rounded bg-amber-100 text-amber-800 border border-amber-200"
                    >
                      {{ term.term }}
                    </span>
                  </div>
                  <div v-else class="text-xs text-gray-500">尚未提供 matched_terms</div>
                </div>

                <div class="space-y-1">
                  <div class="text-xs font-semibold text-gray-600">Metadata</div>
                  <pre class="bg-gray-50 border border-gray-200 rounded p-2 text-xs overflow-auto whitespace-pre-wrap">
{{ prettyJson(debugSelectedHit.metadata) }}</pre>
                </div>
              </template>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Index Tab -->
    <div v-else class="space-y-4">
      <div class="bg-white shadow rounded-lg border border-gray-200 p-4 flex flex-wrap items-start justify-between gap-3">
        <div>
          <h2 class="text-lg font-semibold text-gray-800">Index Browser v2</h2>
          <p class="text-sm text-gray-500">瀏覽索引中的 documents / chunks 與 metadata（只讀觀測）。</p>
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <button
            class="px-3 py-2 bg-indigo-600 text-white rounded-md text-sm disabled:opacity-50"
            :disabled="loadingIndex"
            @click="loadIndexDocuments"
          >
            {{ loadingIndex ? '載入中...' : '載入 / 重新整理' }}
          </button>
          <span v-if="loadingIndex" class="text-xs text-gray-500">同步索引資料...</span>
          <details
            v-if="indexError"
            class="text-xs text-red-700 bg-red-50 border border-red-200 rounded px-2 py-1"
          >
            <summary class="cursor-pointer font-semibold">錯誤</summary>
            <div class="mt-1 break-words">{{ indexError }}</div>
          </details>
          <span v-if="!loadingIndex && lastIndexLoadedAt" class="text-xs text-gray-500">
            上次載入：{{ formatTimestamp(lastIndexLoadedAt) }}
          </span>
          <span v-else-if="!loadingIndex && !indexDocuments.length" class="text-xs text-gray-500">尚未載入資料</span>
        </div>
      </div>

      <div class="bg-white shadow rounded-lg border border-gray-200 p-4 space-y-4">
        <div class="flex items-center justify-between">
          <div class="text-sm font-semibold text-gray-700">Filters</div>
          <button
            class="px-3 py-2 text-sm border border-gray-300 rounded-md bg-white hover:bg-gray-50"
            @click="resetFilters"
          >
            清除篩選
          </button>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-3">
          <label class="flex flex-col text-sm gap-1">
            <span class="text-gray-700">Document ID 包含</span>
            <input
              v-model="filterDocId"
              type="text"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
              placeholder="doc-uuid"
            />
          </label>
          <label class="flex flex-col text-sm gap-1">
            <span class="text-gray-700">Metadata key</span>
            <select
              v-model="filterMetadataKey"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
            >
              <option :value="null">全部</option>
              <option v-for="key in metadataKeys" :key="key" :value="key">{{ key }}</option>
            </select>
          </label>
          <label class="flex flex-col text-sm gap-1">
            <span class="text-gray-700">Metadata value（模糊）</span>
            <input
              v-model="filterMetadataValue"
              type="text"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
              placeholder="demo / source.txt"
            />
          </label>
          <label class="flex flex-col text-sm gap-1">
            <span class="text-gray-700">Chunk 文字（模糊）</span>
            <input
              v-model="filterChunkText"
              type="text"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
              placeholder="角色名 / 關鍵句"
            />
          </label>
          <label class="flex flex-col text-sm gap-1">
            <span class="text-gray-700">Metadata 狀態</span>
            <select
              v-model="filterHasMetadata"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
            >
              <option value="all">不篩選</option>
              <option value="any">doc 或 chunk 有 metadata</option>
              <option value="doc-only">僅 doc metadata</option>
              <option value="chunk-only">僅 chunk metadata</option>
              <option value="none">無 metadata</option>
            </select>
          </label>
          <label class="flex flex-col text-sm gap-1">
            <span class="text-gray-700">最多顯示文件數</span>
            <select
              v-model.number="maxDocuments"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
            >
              <option :value="20">20</option>
              <option :value="50">50</option>
              <option :value="100">100</option>
            </select>
          </label>
          <label class="flex flex-col text-sm gap-1">
            <span class="text-gray-700">每文件最多 chunks</span>
            <select
              v-model.number="maxChunksPerDoc"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
            >
              <option :value="5">5</option>
              <option :value="10">10</option>
              <option :value="50">50</option>
            </select>
          </label>
          <label class="flex flex-col text-sm gap-1">
            <span class="text-gray-700">排序</span>
            <select
              v-model="sortMode"
              class="border border-gray-300 rounded-md px-3 py-2 text-sm"
            >
              <option value="docId-asc">Doc ID ↑</option>
              <option value="docId-desc">Doc ID ↓</option>
              <option value="chunkIndex-asc">Chunk index ↑</option>
              <option value="chunkIndex-desc">Chunk index ↓</option>
            </select>
          </label>
        </div>
      </div>

      <div class="bg-white shadow rounded-lg border border-gray-200 p-4 space-y-4">
        <div class="flex flex-wrap items-center gap-3 text-xs text-gray-600">
          <span>總文件：{{ totalDocuments }} · 總 chunks：{{ totalChunks }}</span>
          <span>Metadata keys：{{ metadataKeys.length }}</span>
          <span>篩選後：{{ filteredDocuments.length }} docs / {{ filteredChunksCount }} chunks</span>
        </div>

        <div v-if="loadingIndex" class="p-6 text-center text-sm text-gray-500">索引載入中...</div>
        <div
          v-else-if="indexError"
          class="p-4 border border-red-200 bg-red-50 rounded text-sm text-red-700 flex items-center justify-between"
        >
          <span class="break-words">{{ indexError }}</span>
          <button
            class="px-3 py-1 text-xs border border-red-300 rounded bg-white hover:bg-red-50"
            @click="loadIndexDocuments"
          >
            重試
          </button>
        </div>
        <div v-else-if="!indexDocuments.length" class="p-6 text-center text-sm text-gray-500">
          目前索引為空，請先 ingest 文檔。
        </div>
        <div v-else-if="!filteredDocuments.length" class="p-6 text-center text-sm text-gray-500">
          無符合條件的文件 / chunks。
        </div>
        <div v-else class="space-y-3">
          <div
            v-for="doc in filteredDocuments"
            :key="doc.documentId"
            class="border border-gray-200 rounded-lg overflow-hidden bg-slate-50"
          >
            <div class="p-3 flex items-start justify-between bg-white">
              <div class="space-y-1 min-w-0">
                <div class="text-sm font-semibold text-gray-800 break-all">{{ doc.documentId }}</div>
                <div class="flex flex-wrap items-center gap-2 text-xs text-gray-500">
                  <span>chunks: {{ doc.chunks.length }}</span>
                  <span v-if="doc.timestamp">timestamp: {{ formatTimestamp(doc.timestamp) }}</span>
                  <span v-if="metadataPreview(doc.metadata) !== '—'" class="truncate max-w-[240px]">
                    metadata: {{ metadataPreview(doc.metadata) }}
                  </span>
                </div>
              </div>
              <div class="flex flex-wrap gap-2">
                <button
                  class="text-xs px-2 py-1 border border-gray-300 rounded bg-white hover:bg-gray-50"
                  @click="toggleDocMetadata(doc.documentId)"
                >
                  {{ showDocMetadata(doc.documentId) ? '收合 metadata' : '展開 metadata' }}
                </button>
                <button
                  class="text-xs px-2 py-1 border border-gray-300 rounded bg-white hover:bg-gray-50"
                  @click="toggleDoc(doc.documentId)"
                >
                  {{ isDocExpanded(doc.documentId) ? '收合 chunks' : '展開 chunks' }}
                </button>
              </div>
            </div>

            <div v-if="showDocMetadata(doc.documentId)" class="border-t border-gray-200 bg-white px-3 py-2">
              <pre class="bg-gray-50 border border-gray-200 rounded p-2 text-xs whitespace-pre-wrap">
{{ prettyJson(doc.metadata) }}</pre>
            </div>

            <div v-if="isDocExpanded(doc.documentId)" class="divide-y divide-gray-200">
              <div v-for="chunk in doc.chunks" :key="chunk.id" class="p-3">
                <div class="flex items-start justify-between">
                  <div>
                    <div class="text-sm font-semibold text-gray-800">
                      Chunk {{ chunk.chunk_index ?? '—' }}
                    </div>
                    <div class="mt-1 flex flex-wrap items-center gap-2 text-xs text-gray-600">
                      <span v-if="chunk.vector_score !== undefined">vector: {{ formatScore(chunk.vector_score) }}</span>
                      <span v-if="chunk.keyword_score !== undefined">keyword: {{ formatScore(chunk.keyword_score) }}</span>
                      <span v-if="chunk.hybrid_score !== undefined">hybrid: {{ formatScore(chunk.hybrid_score) }}</span>
                      <span v-if="metadataPreview(chunk.metadata) !== '—'" class="truncate max-w-[240px]">
                        metadata: {{ metadataPreview(chunk.metadata) }}
                      </span>
                    </div>
                  </div>
                  <div class="flex gap-2 text-xs">
                    <button
                      class="px-2 py-1 border border-gray-300 rounded bg-white hover:bg-gray-50"
                      @click="toggleChunkText(chunk.id)"
                    >
                      {{ isChunkTextExpanded(chunk.id) ? '收合全文' : '展開全文' }}
                    </button>
                    <button
                      class="px-2 py-1 border border-gray-300 rounded bg-white hover:bg-gray-50"
                      @click="toggleChunkMetadata(chunk.id)"
                    >
                      {{ isChunkMetadataExpanded(chunk.id) ? '收合 metadata' : '展開 metadata' }}
                    </button>
                  </div>
                </div>
                <p class="mt-2 text-sm text-gray-800 whitespace-pre-wrap leading-relaxed">
                  {{ isChunkTextExpanded(chunk.id) ? chunk.text : snippet(chunk.text, 240) }}
                </p>
                <div v-if="isChunkMetadataExpanded(chunk.id)" class="mt-2">
                  <pre class="bg-white border border-gray-200 rounded p-2 text-xs whitespace-pre-wrap overflow-auto">
{{ prettyJson(chunk.metadata) }}</pre>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import {
  useRagDebugStore,
  type InspectorChunk,
  type InspectorDocument,
  type RagDebugHit,
} from '@/stores/ragDebugStore'
import { useRagSearchDebugStore } from '@/stores/ragSearchDebugStore'
import type { RagMatchedTerm, RagSearchHit } from '@/api/rag'

const store = useRagDebugStore()
const searchDebugStore = useRagSearchDebugStore()

type TabKey = 'health' | 'search' | 'searchDebug' | 'index'
type SortMode = 'docId-asc' | 'docId-desc' | 'chunkIndex-asc' | 'chunkIndex-desc'
type MetadataPresenceFilter = 'all' | 'doc-only' | 'chunk-only' | 'any' | 'none'

const tabs: Array<{ value: TabKey; label: string }> = [
  { value: 'health', label: 'Health' },
  { value: 'search', label: 'Search' },
  { value: 'searchDebug', label: 'Search Debug' },
  { value: 'index', label: 'Index' },
]

const activeTab = ref<TabKey>('search')

const query = computed({
  get: () => store.query,
  set: (v: string) => (store.query = v),
})
const currentProjectId = computed({
  get: () => store.currentProjectId || '',
  set: (v: string) => (store.currentProjectId = v || ''),
})
const projectId = computed({
  get: () => store.projectId || '',
  set: (v: string) => (store.projectId = v || null),
})
const currentNovelId = computed({
  get: () => store.currentNovelId || '',
  set: (v: string) => (store.currentNovelId = v || null),
})
const novelId = computed({
  get: () => store.novelId || '',
  set: (v: string) => (store.novelId = v || null),
})
const topK = computed({
  get: () => store.topK,
  set: (v: number) => (store.topK = Math.max(1, Number(v) || 1)),
})
const minScore = computed({
  get: () => store.minScore,
  set: (v: number) => (store.minScore = Number.isFinite(v) ? Number(v) : 0),
})

const debugQuery = computed({
  get: () => searchDebugStore.request.query || '',
  set: (v: string) => (searchDebugStore.request.query = v),
})
const debugProjectId = computed({
  get: () => searchDebugStore.request.project_id || '',
  set: (v: string) => (searchDebugStore.request.project_id = v || null),
})
const debugNovelId = computed({
  get: () => searchDebugStore.request.novel_id || '',
  set: (v: string) => (searchDebugStore.request.novel_id = v || null),
})
const debugTopK = computed({
  get: () => searchDebugStore.request.top_k ?? 8,
  set: (v: number) => (searchDebugStore.request.top_k = Math.max(1, Number(v) || 1)),
})
const debugMinScore = computed({
  get: () => searchDebugStore.request.min_score ?? 0,
  set: (v: number) => (searchDebugStore.request.min_score = Number.isFinite(v) ? Number(v) : 0),
})

const hits = computed(() => store.hits)
const selectedHit = computed(() => store.selectedHit)
const loading = computed(() => store.loading)
const error = computed(() => store.error)
const rawResponse = computed(() => store.rawResponse)
const searchTabDebugInfo = computed(() => store.debugInfo)
const health = computed(() => store.health)
const loadingHealth = computed(() => store.loadingHealth)
const page = computed(() => store.page)
const pageSize = computed(() => store.pageSize)
const total = computed(() => store.total)
const totalPages = computed(() => store.totalPages)
const canNextPage = computed(() => store.canLoadNext)
const goPrevPage = () => store.prevPage()
const goNextPage = () => store.nextPage()

const debugHits = computed(() => searchDebugStore.hits)
const debugSelectedHit = computed(() => searchDebugStore.selectedHit)
const debugLoading = computed(() => searchDebugStore.loading)
const debugError = computed(() => searchDebugStore.error)
const debugInfo = computed(() => searchDebugStore.debugInfo)
const debugPage = computed(() => searchDebugStore.page)
const debugPageSize = computed(() => searchDebugStore.pageSize)
const debugTotal = computed(() => searchDebugStore.total)
const debugTotalPages = computed(() => searchDebugStore.totalPages)
const canNextDebugPage = computed(() => searchDebugStore.canLoadNext)
const goPrevDebugPage = () => searchDebugStore.prevPage()
const goNextDebugPage = () => searchDebugStore.nextPage()

const onSearch = () => {
  store.page = 1
  store.searchDebug()
}
const onSelectHit = (hit: RagDebugHit) => {
  store.selectHit(hitKey(hit))
}
const runSearchDebug = () => {
  searchDebugStore.page = 1
  searchDebugStore.runDebugSearch()
}
const onSelectDebugHit = (hit: RagSearchHit) => searchDebugStore.selectHit(hit)
const applyPartition = async () => {
  await store.changePartition(currentProjectId.value || null, currentNovelId.value || null)
  searchDebugStore.setPartition(currentProjectId.value || null, currentNovelId.value || null)
  if (activeTab.value === 'search' && query.value.trim()) {
    await store.searchDebug()
  }
  if (activeTab.value === 'searchDebug' && debugQuery.value.trim()) {
    await searchDebugStore.runDebugSearch()
  }
}

const hitKey = (hit: RagDebugHit | InspectorChunk, fallback?: number) => {
  const doc = (hit as RagDebugHit).doc_id || hit.document_id || (hit as RagDebugHit).id || 'unknown'
  const chunk = hit.chunk_index ?? (hit as RagDebugHit).chunk_id ?? fallback ?? ''
  return `${doc}:${chunk}`
}
const debugHitKey = (hit: RagSearchHit, fallback?: number) => {
  const chunk = hit.chunk_index ?? hit.chunk_id ?? fallback ?? ''
  return `${hit.doc_id}:${chunk}`
}

const formatScore = (n?: number | null) => (typeof n === 'number' ? n.toFixed(4) : '—')
const snippet = (text?: string | null, max = 180) => {
  if (!text) return ''
  return text.length > max ? `${text.slice(0, max)}...` : text
}

const prettyJson = (obj: unknown) => {
  try {
    return JSON.stringify(obj ?? {}, null, 2)
  } catch {
    return String(obj)
  }
}

const escapeHtml = (text: string) =>
  text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')

const highlightWithTerms = (content: string, terms: RagMatchedTerm[]): string => {
  if (!content) return ''
  const base = escapeHtml(content)
  const uniqTerms = Array.from(
    new Set(
      terms
        .map((t) => t.term)
        .filter((t): t is string => typeof t === 'string' && Boolean(t?.trim())),
    ),
  ).sort((a, b) => b.length - a.length)
  if (!uniqTerms.length) return base
  let result = base
  uniqTerms.forEach((term) => {
    const escapedTerm = term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
    const regex = new RegExp(`(${escapedTerm})`, 'gi')
    result = result.replace(regex, '<mark class="bg-amber-200 text-gray-900">$1</mark>')
  })
  return result
}

const matchedTerms = computed<RagMatchedTerm[]>(() => {
  const fromHit = debugSelectedHit.value?.matched_terms ?? null
  const fromBreakdown = debugSelectedHit.value?.score_breakdown?.matched_terms ?? null
  return (fromHit || fromBreakdown || []).filter(
    (item): item is RagMatchedTerm => Boolean(item && typeof item.term === 'string'),
  )
})

const highlightedContent = computed(() => highlightWithTerms(debugSelectedHit.value?.content ?? '', matchedTerms.value))

const debugScoreRows = computed(() => {
  const breakdown = debugSelectedHit.value?.score_breakdown
  if (!breakdown) return []
  const show = [
    { label: 'alpha', value: breakdown.alpha },
    { label: 'beta', value: breakdown.beta },
    { label: 'raw_vector_score', value: breakdown.raw_vector_score },
    { label: 'raw_keyword_score', value: breakdown.raw_keyword_score },
    { label: 'vector_norm', value: breakdown.vector_norm },
    { label: 'keyword_norm', value: breakdown.keyword_norm },
    { label: 'hybrid_score', value: breakdown.hybrid_score },
  ]
  return show.map((row) => ({
    label: row.label,
    value: typeof row.value === 'number' ? formatScore(row.value) : '—',
  }))
})

const formatTimestamp = (value?: string | null) => {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return date.toLocaleString()
}

const goBackToWritingDesk = () => {
  window.location.href = '/writing-desk'
}

const loadHealth = () => store.fetchHealth()

// Index Browser v2 state
const indexDocuments = computed(() => store.indexDocuments)
const loadingIndex = computed(() => store.loadingIndex)
const indexError = computed(() => store.indexError)
const lastIndexLoadedAt = computed(() => store.lastIndexLoadedAt)

const filterDocId = ref('')
const filterMetadataKey = ref<string | null>(null)
const filterMetadataValue = ref('')
const filterChunkText = ref('')
const filterHasMetadata = ref<MetadataPresenceFilter>('all')
const maxDocuments = ref<number>(20)
const maxChunksPerDoc = ref<number>(10)
const sortMode = ref<SortMode>('docId-asc')

const expandedDocs = ref<Set<string>>(new Set())
const expandedDocMetadata = ref<Set<string>>(new Set())
const expandedChunkText = ref<Set<string>>(new Set())
const expandedChunkMetadata = ref<Set<string>>(new Set())

const totalDocuments = computed(() => indexDocuments.value.length)
const totalChunks = computed(() => indexDocuments.value.reduce((sum, doc) => sum + doc.chunks.length, 0))

const metadataKeys = computed<string[]>(() => {
  const keys = new Set<string>()
  indexDocuments.value.forEach((doc) => {
    Object.keys(doc.metadata || {}).forEach((k) => keys.add(k))
    doc.chunks.forEach((chunk) => Object.keys(chunk.metadata || {}).forEach((k) => keys.add(k)))
  })
  return Array.from(keys).sort()
})

const hasMetadataEntries = (meta: Record<string, unknown>): boolean => Object.keys(meta || {}).length > 0

const matchesMetadata = (meta: Record<string, unknown>, key: string, valueTerm: string): boolean => {
  const entries = Object.entries(meta)
  if (!entries.length) return false
  return entries.some(([k, v]) => {
    if (key && k !== key) return false
    if (!valueTerm) return true
    const val =
      typeof v === 'string' || typeof v === 'number' || typeof v === 'boolean'
        ? String(v)
        : Array.isArray(v)
          ? v.map((item) => (typeof item === 'string' ? item : JSON.stringify(item ?? ''))).join(',')
          : JSON.stringify(v ?? '')
    return val.toLowerCase().includes(valueTerm)
  })
}

const chunkIndexValue = (chunk: InspectorChunk): number => {
  if (typeof chunk.chunk_index === 'number') return chunk.chunk_index
  const parsed = Number(chunk.chunk_index)
  return Number.isFinite(parsed) ? parsed : 0
}

const sortChunksByMode = (chunks: InspectorChunk[]): InspectorChunk[] => {
  const sorted = [...chunks]
  const dir = sortMode.value === 'chunkIndex-desc' ? -1 : 1
  if (sortMode.value === 'chunkIndex-asc' || sortMode.value === 'chunkIndex-desc') {
    sorted.sort((a, b) => (chunkIndexValue(a) - chunkIndexValue(b)) * dir)
  } else {
    sorted.sort((a, b) => chunkIndexValue(a) - chunkIndexValue(b))
  }
  return sorted
}

const filteredDocuments = computed<InspectorDocument[]>(() => {
  const docIdTerm = filterDocId.value.trim().toLowerCase()
  const chunkTerm = filterChunkText.value.trim().toLowerCase()
  const metaKey = (filterMetadataKey.value ?? '').trim()
  const metaValueTerm = filterMetadataValue.value.trim().toLowerCase()
  const metaFilterActive = Boolean(metaKey || metaValueTerm)

  const docsAfterDocFilter = indexDocuments.value.filter((doc) => {
    return !docIdTerm || doc.documentId.toLowerCase().includes(docIdTerm)
  })

  const docsAfterMetadataFilter = docsAfterDocFilter.filter((doc) => {
    const docHasMeta = hasMetadataEntries(doc.metadata)
    const chunkHasMeta = doc.chunks.some((chunk) => hasMetadataEntries(chunk.metadata))

    const passesPresence =
      filterHasMetadata.value === 'all' ||
      (filterHasMetadata.value === 'doc-only' && docHasMeta && !chunkHasMeta) ||
      (filterHasMetadata.value === 'chunk-only' && !docHasMeta && chunkHasMeta) ||
      (filterHasMetadata.value === 'any' && (docHasMeta || chunkHasMeta)) ||
      (filterHasMetadata.value === 'none' && !docHasMeta && !chunkHasMeta)

    if (!passesPresence) return false
    if (!metaFilterActive) return true

    const docMetaMatch = matchesMetadata(doc.metadata, metaKey, metaValueTerm)
    const chunkMetaMatch = doc.chunks.some((chunk) => matchesMetadata(chunk.metadata, metaKey, metaValueTerm))
    return docMetaMatch || chunkMetaMatch
  })

  const docsWithChunks = docsAfterMetadataFilter
    .map((doc) => {
      const chunksAfterText = doc.chunks.filter((chunk) =>
        !chunkTerm ? true : chunk.text.toLowerCase().includes(chunkTerm),
      )
      const sortedChunks = sortChunksByMode(chunksAfterText)
      const limitedChunks = sortedChunks.slice(0, Math.max(maxChunksPerDoc.value, 1))
      return { ...doc, chunks: limitedChunks }
    })
    .filter((doc) => doc.chunks.length > 0)

  const docSortDir = sortMode.value === 'docId-desc' ? -1 : 1
  const sortedDocs =
    sortMode.value === 'docId-asc' || sortMode.value === 'docId-desc'
      ? [...docsWithChunks].sort((a, b) => a.documentId.localeCompare(b.documentId) * docSortDir)
      : [...docsWithChunks].sort((a, b) => a.documentId.localeCompare(b.documentId))

  const limitedDocs = sortedDocs.slice(0, Math.max(maxDocuments.value, 1))

  return limitedDocs.map((doc) => ({
    ...doc,
    chunks: sortChunksByMode(doc.chunks),
  }))
})

const filteredChunksCount = computed(() =>
  filteredDocuments.value.reduce((sum, doc) => sum + doc.chunks.length, 0),
)

const toggleSet = (target: { value: Set<string> }, key: string | number) => {
  const normalized = String(key)
  const next = new Set(target.value)
  if (next.has(normalized)) {
    next.delete(normalized)
  } else {
    next.add(normalized)
  }
  target.value = next
}

const isInSet = (target: { value: Set<string> }, key: string | number) => target.value.has(String(key))

const toggleDoc = (docId: string) => toggleSet(expandedDocs, docId)
const isDocExpanded = (docId: string) => isInSet(expandedDocs, docId)
const toggleDocMetadata = (docId: string) => toggleSet(expandedDocMetadata, docId)
const showDocMetadata = (docId: string) => isInSet(expandedDocMetadata, docId)
const toggleChunkText = (chunkId: string | number) => toggleSet(expandedChunkText, chunkId)
const isChunkTextExpanded = (chunkId: string | number) => isInSet(expandedChunkText, chunkId)
const toggleChunkMetadata = (chunkId: string | number) => toggleSet(expandedChunkMetadata, chunkId)
const isChunkMetadataExpanded = (chunkId: string | number) => isInSet(expandedChunkMetadata, chunkId)

const resetFilters = () => {
  filterDocId.value = ''
  filterMetadataKey.value = null
  filterMetadataValue.value = ''
  filterChunkText.value = ''
  filterHasMetadata.value = 'all'
  maxDocuments.value = 20
  maxChunksPerDoc.value = 10
  sortMode.value = 'docId-asc'
}

const loadIndexDocuments = async () => {
  await store.fetchIndexDocuments()
  expandedDocs.value = new Set()
  expandedDocMetadata.value = new Set()
  expandedChunkMetadata.value = new Set()
  expandedChunkText.value = new Set()
}

const formatMetaValue = (val: unknown): string => {
  if (typeof val === 'string') return val
  if (typeof val === 'number' || typeof val === 'boolean') return String(val)
  if (Array.isArray(val)) return val.map((item) => formatMetaValue(item)).join(', ')
  if (val === null || val === undefined) return '—'
  return '[object]'
}

const metadataPreview = (meta: Record<string, unknown>): string => {
  const entries = Object.entries(meta)
  if (!entries.length) return '—'
  return entries
    .slice(0, 3)
    .map(([k, v]) => `${k}: ${formatMetaValue(v)}`)
    .join(' · ')
}
</script>
