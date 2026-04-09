<template>
  <div class="p-6 sm:p-10 space-y-6">
    <header class="pb-4 border-b border-slate-200">
      <h1 class="text-2xl font-bold text-slate-900">小說導入</h1>
      <p class="text-sm text-slate-500">上傳既有文本並讓 AI 協助拆解角色與世界觀。</p>
    </header>

    <section class="bg-white rounded-2xl shadow border border-slate-100 p-6 space-y-4">
      <h2 class="text-lg font-semibold text-slate-800">上傳設定</h2>
      <form class="space-y-4" @submit.prevent="handleUpload">
        <div class="flex flex-col gap-2">
          <label class="text-sm text-slate-500">選擇文件</label>
          <input type="file" accept=".txt,.md,.docx" @change="onFileChange" />
          <p class="text-xs text-slate-400">支援 TXT / MD / DOCX，最大 50MB。</p>
        </div>

        <div class="flex flex-wrap gap-4 text-sm text-slate-600">
          <label class="flex items-center gap-2">
            <input type="checkbox" v-model="autoExtract" />
            上傳後立即拆解
          </label>
          <label class="flex items-center gap-2">
            <span>專案 ID（選填）：</span>
            <input
              v-model="projectId"
              type="text"
              placeholder="project-uuid"
              class="border border-slate-200 rounded px-2 py-1 text-sm"
            />
          </label>
        </div>

        <fieldset class="border border-slate-200 rounded-xl p-4 space-y-2 text-sm text-slate-600">
          <legend class="px-2 text-slate-500">拆解選項</legend>
          <label class="flex items-center gap-2">
            <input type="checkbox" v-model="options.extract_characters" />
            角色資訊
          </label>
          <label class="flex items-center gap-2">
            <input type="checkbox" v-model="options.extract_world_settings" />
            世界觀設定
          </label>
          <label class="flex items-center gap-2">
            <input type="checkbox" v-model="options.extract_relationships" />
            角色關係
          </label>
          <label class="flex items-center gap-2">
            <input type="checkbox" v-model="options.extract_timeline" />
            事件時間線
          </label>
          <label class="flex items-center gap-2">
            <input type="checkbox" v-model="options.extract_plot_points" />
            情節節點
          </label>
          <div class="pt-2 border-t border-slate-100 space-y-2">
            <p class="text-xs text-slate-500">v1.3 靈感衍生</p>
            <label class="flex items-center gap-2">
              <input type="checkbox" v-model="skillTreeEnabled" />
              技能階級樹
            </label>
            <label class="flex items-center gap-2">
              <input type="checkbox" v-model="hooksEnabled" />
              前三篇鉤子
            </label>
            <label class="flex items-center gap-2">
              <input type="checkbox" v-model="goldenLinesEnabled" />
              金句語料
            </label>
          </div>
        </fieldset>

        <button
          type="submit"
          class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm hover:bg-indigo-700 disabled:opacity-50"
          :disabled="!selectedFile || importStore.isUploading"
        >
          {{ importStore.isUploading ? '上傳中...' : '開始上傳' }}
        </button>
        <p v-if="importStore.error" class="text-sm text-red-500">{{ importStore.error }}</p>
      </form>
    </section>

    <section class="bg-white rounded-2xl shadow border border-slate-100 p-6 space-y-4">
      <div class="flex items-center justify-between">
        <h2 class="text-lg font-semibold text-slate-800">導入歷史</h2>
        <button class="text-sm text-indigo-600 hover:underline" @click="importStore.fetchHistory()">重新整理</button>
      </div>

      <div v-if="!importStore.records.length" class="text-sm text-slate-400 text-center py-8">
        尚未有導入記錄
      </div>

      <ul v-else class="space-y-3">
        <li
          v-for="record in importStore.records"
          :key="record.id"
          class="border border-slate-100 rounded-xl p-4 flex flex-col gap-2"
        >
          <div class="flex items-center justify-between">
            <div>
              <p class="font-semibold text-slate-800">{{ record.filename }}</p>
              <p class="text-xs text-slate-400">{{ new Date(record.created_at).toLocaleString() }} · {{ record.file_format }}</p>
            </div>
            <span class="text-xs px-2 py-0.5 rounded-full"
              :class="statusColor(record.extraction_status)">
              {{ record.extraction_status }}
            </span>
          </div>
          <div class="text-xs text-slate-500 flex items-center gap-2">
            <button
              class="text-indigo-500 hover:underline"
              @click="importStore.refreshRecord(record.id)"
            >
              檢視結果
            </button>
            <button
              v-if="record.extraction_status === 'pending'"
              :data-testid="`manual-trigger-${record.id}`"
              class="text-indigo-600 hover:underline disabled:opacity-50"
              :disabled="manualTriggering[record.id]"
              @click="handleManualTrigger(record.id)"
            >
              {{ manualTriggering[record.id] ? '拆解中…' : '手動拆解' }}
            </button>
            <span v-if="record.project_id">· 已關聯專案 {{ record.project_id }}</span>
            <button
              class="text-indigo-500 hover:underline"
              @click="togglePlanPreview(record.id)"
            >
              {{ planExpanded[record.id] ? '收合拆解計畫' : '預覽拆解計畫' }}
            </button>
            <button
              v-if="['processing', 'pending'].includes(record.extraction_status)"
              class="text-rose-500 hover:underline disabled:opacity-50"
              :disabled="importStore.canceling[record.id]"
              @click="cancelImportJob(record.id)"
            >
              {{ importStore.canceling[record.id] ? '停止中…' : '停止拆解' }}
            </button>
            <button
              v-if="canClearPartial(record)"
              class="text-amber-600 hover:underline disabled:opacity-50"
              :disabled="clearingPartial[record.id]"
              @click="handleClearPartial(record.id)"
            >
              {{ clearingPartial[record.id] ? '清除中…' : '清除半成品' }}
            </button>
            <span v-if="importStore.planLoading[record.id]" class="text-xs text-slate-400">計畫載入中...</span>
            <span v-else-if="importStore.planErrors[record.id]" class="text-xs text-rose-500">
              {{ importStore.planErrors[record.id] }}
            </span>
          </div>
          <div
            v-if="planExpanded[record.id] && importStore.planPreviews[record.id]"
            class="bg-slate-50 border border-slate-200 rounded-lg p-4 space-y-3 text-xs text-slate-600"
          >
            <div class="flex flex-wrap gap-3">
              <span>原始 chunk：{{ importStore.planPreviews[record.id].chunk_count }}</span>
              <span>預期請求：{{ importStore.planPreviews[record.id].expected_requests }}</span>
              <span>快取命中：{{ importStore.planPreviews[record.id].cached_requests }}</span>
              <span>需重新計算：{{ importStore.planPreviews[record.id].new_requests }}</span>
            </div>
            <table class="w-full text-left border-collapse">
              <thead>
                <tr class="text-slate-500">
                  <th class="py-1">維度</th>
                  <th class="py-1">總 chunk</th>
                  <th class="py-1">快取命中</th>
                  <th class="py-1">需新計算</th>
                </tr>
              </thead>
              <tbody>
                <tr
                  v-for="task in importStore.planPreviews[record.id].tasks"
                  :key="`${record.id}-${task.dimension}`"
                  class="border-t border-slate-200"
                >
                  <td class="py-1 font-medium text-slate-700">{{ task.dimension }}</td>
                  <td class="py-1">{{ task.total_chunks }}</td>
                  <td class="py-1">{{ task.cached_chunks }}</td>
                  <td class="py-1">
                    <span :class="task.new_chunks ? 'text-rose-500' : 'text-slate-400'">
                      {{ task.new_chunks }}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <div v-if="record.total_chunks" class="text-xs text-slate-400">
            新計算 {{ record.new_chunk_count ?? 0 }} · 快取 {{ record.cached_chunk_count ?? 0 }} · 共 {{ record.total_chunks }}
          </div>
          <div v-if="record.extraction_status === 'processing'" class="space-y-1">
            <div class="h-2 w-full bg-slate-200 rounded-full overflow-hidden">
              <div
                class="h-full bg-indigo-500 transition-all duration-500"
                :style="{ width: Math.min(record.progress_percent, 100) + '%' }"
              ></div>
            </div>
            <p class="text-xs text-slate-400">
              拆解進度 {{ record.progress_percent }}%
              <template v-if="record.total_chunks">
                （{{ record.current_chunk }} / {{ record.total_chunks }}）
              </template>
              <template v-else>
                （計算中）
              </template>
            </p>
          </div>
          <p v-else-if="record.extraction_status === 'pending'" class="text-xs text-slate-400">等待拆解中</p>
          <div v-if="record.dimension_status" class="flex flex-wrap gap-2 text-xs text-slate-500">
            <span
              v-for="(info, dimensionKey) in record.dimension_status"
              :key="`${record.id}-${dimensionKey}`"
              class="px-2 py-0.5 rounded-full border"
              :class="dimensionStatusClass(info.status)"
            >
              {{ dimensionLabel(dimensionKey) }} · {{ info.status }}
              <template v-if="info.error">（{{ info.error }}）</template>
            </span>
          </div>
        </li>
      </ul>
    </section>

    <section class="bg-white rounded-2xl shadow border border-slate-100 p-6 space-y-4">
      <div class="flex items-center justify-between">
        <h2 class="text-lg font-semibold text-slate-800">最新拆解結果</h2>
        <button
          class="text-sm text-slate-400 hover:text-slate-600"
          @click="latestDisplayRecord && importStore.refreshRecord(latestDisplayRecord.id)"
          :disabled="!latestDisplayRecord"
        >
          重新整理
        </button>
      </div>

      <div v-if="latestResult" class="space-y-4">
        <div
          v-if="latestRuntimeChainFailure"
          data-testid="runtime-chain-failure"
          class="rounded-xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700"
        >
          <p class="font-semibold">runtime chain proof 缺失</p>
          <p class="mt-1 text-xs text-rose-600">{{ latestRuntimeChainFailure }}</p>
        </div>
        <section
          v-if="latestNovelDecomp"
          data-testid="runtime-chain-panel"
          class="rounded-xl border border-slate-200 bg-slate-50 p-4 space-y-3"
        >
          <div class="flex items-center justify-between gap-4">
            <div>
              <p class="text-xs uppercase tracking-wide text-slate-400">Runtime Chain</p>
              <p class="text-sm font-semibold text-slate-800">{{ latestNovelDecomp.status }}</p>
            </div>
            <span class="text-xs text-slate-500">{{ latestNovelDecomp.invariant_id }}</span>
          </div>
          <dl class="grid md:grid-cols-2 gap-3 text-sm text-slate-600">
            <div>
              <dt class="text-xs uppercase tracking-wide text-slate-400">Canonical Ingest Path</dt>
              <dd class="break-all text-slate-700">{{ latestNovelDecomp.canonical_ingest_path }}</dd>
            </div>
            <div>
              <dt class="text-xs uppercase tracking-wide text-slate-400">Documents Prepared</dt>
              <dd class="text-slate-700">{{ latestNovelDecomp.documents_prepared }}</dd>
            </div>
            <div>
              <dt class="text-xs uppercase tracking-wide text-slate-400">Ingest Documents</dt>
              <dd class="text-slate-700">{{ latestNovelDecomp.ingest_report.total_documents }}</dd>
            </div>
            <div>
              <dt class="text-xs uppercase tracking-wide text-slate-400">Ingest Chunks</dt>
              <dd class="text-slate-700">{{ latestNovelDecomp.ingest_report.total_chunks }}</dd>
            </div>
          </dl>
        </section>
        <div v-if="mappingSummary" class="grid sm:grid-cols-2 gap-3 text-sm">
          <div class="rounded-xl border border-slate-200 bg-slate-50 p-4">
            <p class="text-xs uppercase tracking-wide text-slate-400">映射完成</p>
            <p class="text-base font-semibold text-slate-800">關係 {{ mappingSummary.relations_written }} 條</p>
            <p class="text-xs text-slate-500">Plot 節點 {{ mappingSummary.plot_nodes_written }} · 邊 {{ mappingSummary.plot_edges_written }} · 故事線 {{ mappingSummary.storylines_written }}</p>
          </div>
          <div class="rounded-xl border border-slate-200 bg-slate-50 p-4">
            <p class="text-xs uppercase tracking-wide text-slate-400">Project / Import</p>
            <p class="text-sm text-slate-700">{{ mappingSummary.project_id }} ｜ Import #{{ mappingSummary.import_id }}</p>
            <div class="flex gap-2 mt-2">
              <button class="btn-outline text-xs" @click="jumpToDramaticGraph">查看關係圖</button>
              <button class="btn-outline text-xs" @click="jumpToPlotGraph">查看劇情圖</button>
            </div>
          </div>
        </div>
        <div class="grid md:grid-cols-2 gap-4">
          <section class="p-4 border border-slate-200 rounded-xl space-y-2 max-h-72 overflow-auto">
            <h3 class="text-sm font-semibold text-slate-700">角色（{{ selectedCharacters.length }} / {{ (latestResult?.characters?.length) ?? 0 }})</h3>
            <label v-for="(character, index) in (latestResult?.characters ?? [])" :key="'char-'+index" class="flex items-start gap-2 text-sm text-slate-600">
              <input type="checkbox" :value="character" v-model="selectedCharacters" />
              <span>
                <strong>{{ character.name || '未命名角色' }}</strong>
                <small class="block text-slate-400">{{ character.identity || character.personality || '（暫無描述）' }}</small>
              </span>
            </label>
          </section>
          <section class="p-4 border border-slate-200 rounded-xl space-y-2 max-h-72 overflow-auto">
            <h3 class="text-sm font-semibold text-slate-700">世界觀（{{ selectedWorldSettings.length }} / {{ (latestResult?.world_settings?.length) ?? 0 }})</h3>
            <label v-for="(world, index) in (latestResult?.world_settings ?? [])" :key="'world-'+index" class="flex items-start gap-2 text-sm text-slate-600">
              <input type="checkbox" :value="world" v-model="selectedWorldSettings" />
              <span>
                <strong>{{ world.name || '未命名世界' }}</strong>
                <small class="block text-slate-400">{{ world.description || world.core_rules || '（暫無描述）' }}</small>
              </span>
            </label>
          </section>
        </div>

        <div class="grid md:grid-cols-3 gap-4">
          <section class="p-4 border border-slate-200 rounded-xl space-y-2 max-h-72 overflow-auto">
            <div class="flex items-center justify-between">
              <h3 class="text-sm font-semibold text-slate-700">技能階級樹</h3>
              <button class="text-xs text-indigo-600 hover:underline" @click="copyCustomText('skill_tree')" :disabled="!latestCustom.skill_tree">複製</button>
            </div>
            <p class="text-xs text-slate-500" v-if="!latestCustom.skill_tree">尚無資料</p>
            <pre v-else class="text-xs text-slate-700 whitespace-pre-wrap bg-slate-50 border border-slate-100 rounded-lg p-3 leading-relaxed max-h-52 overflow-auto">{{ formatCustom(latestCustom.skill_tree) }}</pre>
          </section>
          <section class="p-4 border border-slate-200 rounded-xl space-y-2 max-h-72 overflow-auto">
            <div class="flex items-center justify-between">
              <h3 class="text-sm font-semibold text-slate-700">前三篇鉤子</h3>
              <button class="text-xs text-indigo-600 hover:underline" @click="copyCustomText('hooks_top3')" :disabled="!latestCustom.hooks_top3">複製</button>
            </div>
            <p class="text-xs text-slate-500" v-if="!latestCustom.hooks_top3">尚無資料</p>
            <pre v-else class="text-xs text-slate-700 whitespace-pre-wrap bg-slate-50 border border-slate-100 rounded-lg p-3 leading-relaxed max-h-52 overflow-auto">{{ formatCustom(latestCustom.hooks_top3) }}</pre>
          </section>
          <section class="p-4 border border-slate-200 rounded-xl space-y-2 max-h-72 overflow-auto">
            <div class="flex items-center justify-between">
              <h3 class="text-sm font-semibold text-slate-700">金句語料</h3>
              <button class="text-xs text-indigo-600 hover:underline" @click="copyCustomText('golden_lines')" :disabled="!latestCustom.golden_lines">複製</button>
            </div>
            <p class="text-xs text-slate-500" v-if="!latestCustom.golden_lines">尚無資料</p>
            <pre v-else class="text-xs text-slate-700 whitespace-pre-wrap bg-slate-50 border border-slate-100 rounded-lg p-3 leading-relaxed max-h-52 overflow-auto">{{ formatCustom(latestCustom.golden_lines) }}</pre>
          </section>
        </div>

        <div class="flex items-center gap-3">
          <button
            class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm disabled:opacity-50 disabled:cursor-not-allowed"
            :disabled="isSavingResources || (!selectedCharacters.length && !selectedWorldSettings.length) || !!latestRuntimeChainFailure"
            @click="saveSelections"
          >
            {{ isSavingResources ? '保存中...' : '保存到資源庫' }}
          </button>
          <button
            class="px-4 py-2 rounded-lg bg-slate-900 text-white text-sm disabled:opacity-50"
            :disabled="directAddLoading || !latestResult || !!latestRuntimeChainFailure"
            @click="openSelectorWithCurrentSelection"
          >
            {{ directAddLoading ? '準備加入中...' : '直接加入專案' }}
          </button>
        </div>
        <p v-if="saveMessage" class="text-sm text-green-600">{{ saveMessage }}</p>
      </div>
      <div v-else-if="processingRecord" class="space-y-3 text-sm text-slate-500">
        <p>拆解進行中，請稍候，結果產生後會自動更新。</p>
        <div class="h-2 w-full bg-slate-200 rounded-full overflow-hidden">
          <div
            class="h-full bg-indigo-500 transition-all duration-500"
            :style="{ width: Math.min(processingRecord.progress_percent, 100) + '%' }"
          ></div>
        </div>
        <p class="text-xs text-slate-400">
          進度 {{ processingRecord.progress_percent }}%
          <template v-if="processingRecord.total_chunks">
            （{{ processingRecord.current_chunk }} / {{ processingRecord.total_chunks }}）
          </template>
          <template v-else>
            （計算中）
          </template>
        </p>
        <p v-if="processingRecord.total_chunks" class="text-xs text-slate-400">
          新計算 {{ processingRecord.new_chunk_count ?? 0 }} · 快取 {{ processingRecord.cached_chunk_count ?? 0 }}
        </p>
      </div>
      <p v-else class="text-sm text-slate-400">尚未有可預覽的拆解結果。</p>
    </section>
  </div>
  <ResourceSelector
    :open="isSelectorOpen"
    :initial-selection="selectorPreset || undefined"
    @close="handleSelectorClose"
    @linked="handleSelectorLinked"
  />
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { useNovelImportStore } from '@/stores/novelImport'
import { useResourceLibraryStore } from '@/stores/resourceLibrary'
import ResourceSelector from '@/components/library/ResourceSelector.vue'
import { isNovelDecompRuntimePayload, type ExtractionOptions, type NovelImportRecord } from '@/api/import'
import type { ResourceType } from '@/api/resourceLibrary'

const importStore = useNovelImportStore()
const resourceStore = useResourceLibraryStore()
const router = useRouter()

const selectedFile = ref<File | null>(null)
const autoExtract = ref(true)
const projectId = ref('')
const options = reactive<ExtractionOptions>({
  extract_characters: true,
  extract_world_settings: true,
  extract_relationships: true,
  extract_timeline: false,
  extract_plot_points: false,
  custom_dimensions: ['skill_tree', 'hooks_top3', 'golden_lines'],
})
const skillTreeEnabled = ref(true)
const hooksEnabled = ref(true)
const goldenLinesEnabled = ref(true)

const selectedCharacters = ref<any[]>([])
const selectedWorldSettings = ref<any[]>([])
const saveMessage = ref('')
const isSavingResources = ref(false)
const directAddLoading = ref(false)
const isSelectorOpen = ref(false)
const selectorPreset = ref<{ type: ResourceType; ids: number[] } | null>(null)
const pollingTimer = ref<number | null>(null)
const planExpanded = ref<Record<number, boolean>>({})
const clearingPartial = ref<Record<number, boolean>>({})
const manualTriggering = ref<Record<number, boolean>>({})
const dimensionLabels: Record<string, string> = {
  characters: '角色',
  world_settings: '世界觀',
  relationships: '關係',
  timeline: '時間線',
  plot_points: '情節',
  skill_tree: '技能階級樹',
  hooks_top3: '前三篇鉤子',
  golden_lines: '金句語料',
}
const selectedCustomDimensions = computed(() => {
  const dims: string[] = []
  if (skillTreeEnabled.value) dims.push('skill_tree')
  if (hooksEnabled.value) dims.push('hooks_top3')
  if (goldenLinesEnabled.value) dims.push('golden_lines')
  return dims
})

const onFileChange = (event: Event) => {
  const target = event.target as HTMLInputElement
  selectedFile.value = target.files?.[0] ?? null
}

const syncCustomDimensions = () => {
  options.custom_dimensions = selectedCustomDimensions.value
}

const statusColor = (status: string) => {
  switch (status) {
    case 'completed':
      return 'bg-green-100 text-green-700'
    case 'processing':
      return 'bg-yellow-100 text-yellow-700'
    case 'failed':
      return 'bg-red-100 text-red-600'
    default:
      return 'bg-slate-100 text-slate-600'
  }
}

const latestDisplayRecord = computed(() => importStore.latestRecord ?? importStore.records[0] ?? null)
const latestResult = computed(() => latestDisplayRecord.value?.extraction_result)
const latestNovelDecomp = computed(() => {
  const candidate = latestResult.value?.novel_decomp
  return isNovelDecompRuntimePayload(candidate) ? candidate : null
})
const latestRuntimeChainFailure = computed(() => {
  const latestRecord = latestDisplayRecord.value
  if (!latestRecord || latestRecord.extraction_status !== 'completed') {
    return null
  }
  if (latestNovelDecomp.value) {
    return null
  }
  return 'completed，但 extraction_result.novel_decomp 缺失或格式不合法。'
})
const mappingSummary = computed(() => latestResult.value?.mapping)
const latestCustom = computed<Record<string, any>>(() => latestResult.value?.custom || {})
const processingRecord = computed(() => importStore.records.find((record) => record.extraction_status === 'processing') ?? null)
const hasProcessing = computed(() => importStore.records.some((record) => record.extraction_status === 'processing'))

const startPolling = () => {
  if (pollingTimer.value !== null) return
  pollingTimer.value = window.setInterval(async () => {
    try {
      await importStore.fetchHistory()
      const active = importStore.latestRecord ?? processingRecord.value ?? importStore.records[0] ?? null
      if (active) {
        await importStore.refreshRecord(active.id)
      }
    } catch (error) {
      console.error('輪詢拆解狀態失敗', error)
    }
  }, 5000)
}

const stopPolling = () => {
  if (pollingTimer.value !== null) {
    clearInterval(pollingTimer.value)
    pollingTimer.value = null
  }
}

watch(hasProcessing, (value) => {
  if (value) {
    startPolling()
  } else {
    stopPolling()
  }
})

watch(
  () => [skillTreeEnabled.value, hooksEnabled.value, goldenLinesEnabled.value],
  () => {
    syncCustomDimensions()
  },
)

onMounted(async () => {
  await importStore.fetchHistory()
  if (hasProcessing.value) {
    startPolling()
  }
})

onBeforeUnmount(() => {
  stopPolling()
})

const handleUpload = async () => {
  if (!selectedFile.value) return
  syncCustomDimensions()
  planExpanded.value = {}
  const result = await importStore.upload({
    file: selectedFile.value,
    autoExtract: autoExtract.value,
    projectId: projectId.value || undefined,
    options,
  })
  selectedFile.value = null
  if (result.extraction_status === 'processing') {
    startPolling()
  }
}

const handleManualTrigger = async (recordId: number) => {
  if (manualTriggering.value[recordId]) return
  try {
    manualTriggering.value[recordId] = true
    const result = await importStore.triggerExtraction(recordId, normalizeOptions())
    if (result.extraction_status === 'processing') {
      startPolling()
    }
  } catch (error) {
    console.error('手動拆解失敗', error)
    saveMessage.value = error instanceof Error ? error.message : '手動拆解失敗'
  } finally {
    manualTriggering.value[recordId] = false
  }
}

const handleSelectorClose = () => {
  isSelectorOpen.value = false
}

const openSelectorWithCurrentSelection = async () => {
  if (directAddLoading.value || !latestResult.value) return
  try {
    directAddLoading.value = true
    const hasSelection = selectedCharacters.value.length || selectedWorldSettings.value.length
    if (!hasSelection) {
      saveMessage.value = '請先勾選要加入專案的資源'
      return
    }
    const { characterIds, worldIds } = await persistSelectionsToLibrary({ preserveSelection: true })
    if (!characterIds.length && !worldIds.length) {
      return
    }
    selectorPreset.value = characterIds.length
      ? { type: 'character', ids: characterIds }
      : { type: 'world_setting', ids: worldIds }
    selectedCharacters.value = []
    selectedWorldSettings.value = []
    isSelectorOpen.value = true
  } catch (error) {
    console.error('準備加入專案時失敗', error)
    saveMessage.value = error instanceof Error ? error.message : '無法準備加入專案'
  } finally {
    directAddLoading.value = false
  }
}

const handleSelectorLinked = () => {
  saveMessage.value = '已直接加入專案'
  resourceStore.fetchAll(resourceStore.filters)
  setTimeout(() => (saveMessage.value = ''), 3000)
}

const normalizeOptions = (): ExtractionOptions => ({
  extract_characters: options.extract_characters,
  extract_world_settings: options.extract_world_settings,
  extract_relationships: options.extract_relationships,
  extract_timeline: options.extract_timeline ?? false,
  extract_plot_points: options.extract_plot_points ?? false,
  custom_dimensions: selectedCustomDimensions.value.length ? [...selectedCustomDimensions.value] : null,
})

const togglePlanPreview = async (recordId: number) => {
  const currentlyOpen = planExpanded.value[recordId] ?? false
  if (currentlyOpen) {
    planExpanded.value[recordId] = false
    return
  }
  planExpanded.value[recordId] = true
  try {
    await importStore.previewPlan(recordId, normalizeOptions())
  } catch (error) {
    console.error('取得拆解計畫失敗', error)
  }
}

const cancelImportJob = async (recordId: number) => {
  try {
    await importStore.cancelImport(recordId)
    planExpanded.value[recordId] = false
  } catch (error) {
    console.error('停止拆解失敗', error)
    saveMessage.value = error instanceof Error ? error.message : '停止拆解失敗'
  }
}

const dimensionLabel = (key: string) => dimensionLabels[key] ?? key

const dimensionStatusClass = (status: string) => {
  switch (status) {
    case 'completed':
      return 'border-green-200 text-green-600 bg-green-50'
    case 'processing':
      return 'border-yellow-200 text-yellow-700 bg-yellow-50'
    case 'failed':
      return 'border-rose-200 text-rose-600 bg-rose-50'
    case 'pending':
    default:
      return 'border-slate-200 text-slate-500 bg-white'
  }
}

const hasIncompleteDimensions = (record: NovelImportRecord) => {
  if (!record.dimension_status) return false
  return Object.values(record.dimension_status).some((info) => info.status !== 'completed')
}

const canClearPartial = (record: NovelImportRecord) => {
  return record.dimension_status && record.extraction_status !== 'completed' && hasIncompleteDimensions(record)
}

const handleClearPartial = async (recordId: number) => {
  try {
    clearingPartial.value[recordId] = true
    await importStore.clearPartial(recordId)
  } catch (error) {
    console.error('清除半成品失敗', error)
    saveMessage.value = error instanceof Error ? error.message : '清除半成品失敗'
  } finally {
    clearingPartial.value[recordId] = false
  }
}

const formatCustom = (payload: any) => {
  if (typeof payload === 'string') return payload
  try {
    return JSON.stringify(payload, null, 2)
  } catch {
    return String(payload)
  }
}

const copyCustomText = async (key: string) => {
  const value = latestCustom.value[key]
  if (!value || typeof navigator === 'undefined' || !navigator.clipboard) return
  const text = formatCustom(value)
  await navigator.clipboard.writeText(text)
  saveMessage.value = `已複製 ${dimensionLabel(key)}`
  setTimeout(() => (saveMessage.value = ''), 2000)
}

const jumpToDramaticGraph = () => {
  if (!mappingSummary.value?.project_id) return
  router.push({ path: '/relations', query: { projectId: mappingSummary.value.project_id } })
}

const jumpToPlotGraph = () => {
  if (!mappingSummary.value?.project_id) return
  router.push({ path: '/plot-graph', query: { projectId: mappingSummary.value.project_id } })
}

watch(
  () => mappingSummary.value?.project_id,
  (projectId) => {
    if (projectId && latestDisplayRecord.value?.extraction_status === 'completed') {
      router.push({ path: '/relations', query: { projectId } })
    }
  },
  { flush: 'post' },
)

const persistSelectionsToLibrary = async (config: { preserveSelection?: boolean } = {}) => {
  if (!selectedCharacters.value.length && !selectedWorldSettings.value.length) {
    saveMessage.value = '請先勾選要保存的資源'
    return { characterIds: [] as number[], worldIds: [] as number[] }
  }
  const createdCharacterIds: number[] = []
  const createdWorldIds: number[] = []

  for (const character of selectedCharacters.value) {
    const created = await resourceStore.createCharacter({
      name: character.name || '未命名角色',
      identity: character.identity,
      personality: character.personality,
      goals: character.goals,
      abilities: character.abilities,
      appearance: character.appearance,
      background_story: character.background_story,
      tags: character.tags,
      is_public: false,
      source: 'imported',
    })
    createdCharacterIds.push(created.id)
  }

  for (const world of selectedWorldSettings.value) {
    const created = await resourceStore.createWorldSetting({
      name: world.name || '未命名世界',
      description: world.description,
      core_rules: world.core_rules,
      technology_level: world.technology_level,
      magic_system: world.magic_system,
      tags: world.tags,
      is_public: false,
      source: 'imported',
    })
    createdWorldIds.push(created.id)
  }

  await resourceStore.fetchAll(resourceStore.filters)

  if (!config.preserveSelection) {
    selectedCharacters.value = []
    selectedWorldSettings.value = []
  }

  return { characterIds: createdCharacterIds, worldIds: createdWorldIds }
}

const saveSelections = async () => {
  if (isSavingResources.value) return
  try {
    isSavingResources.value = true
    const { characterIds, worldIds } = await persistSelectionsToLibrary()
    if (!characterIds.length && !worldIds.length) {
      return
    }
    saveMessage.value = '已保存選擇至資源庫'
  } catch (error) {
    console.error('保存資源失敗', error)
    saveMessage.value = error instanceof Error ? error.message : '保存失敗'
  } finally {
    isSavingResources.value = false
  }
}
</script>
