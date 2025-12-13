<template>
  <div class="p-6 lg:p-8 space-y-6">
    <header class="flex flex-wrap items-center gap-4 justify-between">
      <div>
        <h1 class="text-2xl font-semibold text-slate-900">批次任務</h1>
        <p class="text-sm text-slate-500">選擇資料夾或逐檔上傳，系統會依序處理，不會因錯誤中斷。</p>
      </div>
      <div class="flex gap-2">
        <button class="px-4 py-2 text-sm border border-slate-200 rounded-lg text-slate-600 hover:bg-slate-100" @click="openCreateModal">
          新建任務
        </button>
        <button class="px-4 py-2 text-sm border border-slate-200 rounded-lg text-slate-600 hover:bg-slate-100" @click="refreshJobs">
          重新整理
        </button>
      </div>
    </header>

    <div v-if="errorMessage" class="p-3 bg-rose-50 border border-rose-100 text-sm text-rose-600 rounded-lg">
      {{ errorMessage }}
    </div>

    <div class="grid lg:grid-cols-[1fr_360px] gap-6">
      <section class="space-y-3">
        <div
          v-for="job in jobs"
          :key="job.id"
          :class="['border rounded-xl p-4 cursor-pointer transition', selectedJobId === job.id ? 'border-indigo-300 bg-indigo-50/40' : 'border-slate-200 bg-white']"
          @click="selectJob(job.id)"
        >
          <div class="flex justify-between items-start gap-3">
            <div>
              <p class="text-xs uppercase tracking-wider text-slate-400">{{ job.job_type === 'novel' ? '小說導入' : '素材匯入' }}</p>
              <h3 class="text-lg font-semibold text-slate-900">任務 #{{ job.id }}</h3>
              <p class="text-xs text-slate-500">建立於 {{ formatDate(job.created_at) }}</p>
            </div>
            <span class="px-2 py-0.5 text-xs rounded-full border" :class="statusBadge(job.status)">
              {{ job.status }}
            </span>
          </div>
          <div class="mt-3 space-y-1 text-sm text-slate-600">
            <p>總檔案：{{ job.total_items }} · 已處理：{{ job.processed_items }} · 成功：{{ job.success_count }} · 失敗：{{ job.fail_count }}</p>
            <div class="w-full bg-slate-100 h-2 rounded-full overflow-hidden">
              <div
                class="h-full bg-indigo-500 transition-all"
                :style="{ width: progressPercent(job) + '%' }"
              ></div>
            </div>
          </div>
        </div>
        <div v-if="!jobs.length && !batchJobStore.loadingList" class="text-sm text-center text-slate-500 border border-dashed border-slate-200 rounded-xl py-12">
          目前尚無批次任務，點擊「新建任務」開始匯入大量小說或素材。
        </div>
      </section>

      <aside class="border border-slate-200 rounded-2xl bg-white p-4 lg:p-6 min-h-[420px] space-y-4">
        <template v-if="currentJob">
          <div class="flex justify-between items-start gap-3">
            <div>
              <p class="text-xs uppercase tracking-wider text-slate-400">{{ currentJob.job_type === 'novel' ? '小說導入' : '素材匯入' }}</p>
              <h2 class="text-xl font-semibold text-slate-900">任務 #{{ currentJob.id }}</h2>
              <p class="text-xs text-slate-500">狀態：<span class="font-medium">{{ currentJob.status }}</span></p>
            </div>
            <button
              v-if="currentJob.status === 'queued' || currentJob.status === 'processing'"
              class="text-xs px-3 py-1 rounded-full border border-rose-200 text-rose-600 hover:bg-rose-50"
              @click="handleCancelJob(currentJob.id)"
            >
              取消
            </button>
          </div>

          <div class="text-xs text-slate-500 space-y-1">
            <p>創建：{{ formatDate(currentJob.created_at) }}</p>
            <p>開始：{{ currentJob.started_at ? formatDate(currentJob.started_at) : '尚未開始' }}</p>
            <p>結束：{{ currentJob.finished_at ? formatDate(currentJob.finished_at) : '尚未結束' }}</p>
          </div>

          <div class="flex flex-col gap-2">
            <label class="text-xs text-slate-500">追加檔案</label>
            <input ref="fileInput" type="file" multiple class="text-sm text-slate-600" @change="handleFileSelection" />
          </div>

          <div class="mt-4 border-t border-slate-200 pt-4 space-y-2">
            <h3 class="text-sm font-semibold text-slate-700">檔案列表</h3>
            <div v-if="!currentJob.items.length" class="text-xs text-slate-400">尚無檔案</div>
            <div v-else class="max-h-80 overflow-auto space-y-2">
              <div
                v-for="item in currentJob.items"
                :key="item.id"
                class="border border-slate-100 rounded-lg p-3 text-xs"
              >
                <div class="flex justify-between">
                  <span class="font-semibold text-slate-700">{{ item.sequence_no }}. {{ item.filename }}</span>
                  <span class="px-2 py-0.5 rounded-full border" :class="statusBadge(item.status)">{{ item.status }}</span>
                </div>
                <p v-if="item.result_reference" class="text-slate-500 mt-1">結果：{{ item.result_reference }}</p>
                <p v-if="item.error_message" class="text-rose-500 mt-1">錯誤：{{ item.error_message }}</p>
              </div>
            </div>
          </div>
        </template>
        <template v-else>
          <div class="h-full flex flex-col items-center justify-center space-y-2 text-slate-500">
            <p class="text-lg font-semibold">未選擇任務</p>
            <p class="text-sm">從左側選擇任務即可查看詳細進度。</p>
          </div>
        </template>
      </aside>
    </div>

    <!-- Create Job Modal -->
    <div
      v-if="showCreateModal"
      class="fixed inset-0 bg-slate-900/50 flex items-center justify-center z-50 p-4"
      @click.self="closeCreateModal"
    >
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto">
        <header class="p-6 border-b border-slate-200">
          <h2 class="text-lg font-semibold text-slate-900">新建批次任務</h2>
          <p class="text-sm text-slate-500">選擇任務類型與預設設定，稍後可在任務詳細頁補上檔案。</p>
        </header>
        <div class="p-6 space-y-4">
          <div>
            <label class="text-xs text-slate-500 block mb-1">任務類型 *</label>
            <select v-model="form.job_type" class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-indigo-100">
              <option value="novel">小說導入</option>
              <option value="material">素材匯入</option>
            </select>
          </div>
          <div>
            <label class="text-xs text-slate-500 block mb-1">預設選項（JSON，可留空）</label>
            <textarea
              v-model="form.options"
              rows="6"
              class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-indigo-100"
              placeholder='例如：{"auto_extract": true, "project_id": "..."}'
            ></textarea>
            <p class="text-xs text-slate-400 mt-1">內容需符合 JSON 格式，可用於設定拆解選項、素材分類、標籤等。</p>
          </div>
        </div>
        <footer class="p-6 border-t border-slate-200 flex justify-end gap-3">
          <button class="px-4 py-2 rounded-lg border border-slate-200 text-slate-600" @click="closeCreateModal">取消</button>
          <button class="px-4 py-2 rounded-lg bg-indigo-600 text-white hover:bg-indigo-700 disabled:opacity-50" :disabled="creatingJob" @click="handleCreateJob">
            {{ creatingJob ? '建立中…' : '建立任務' }}
          </button>
        </footer>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useBatchJobStore } from '@/stores/batchJobs'

const batchJobStore = useBatchJobStore()
const showCreateModal = ref(false)
const creatingJob = ref(false)
const selectedJobId = ref<number | null>(null)
const errorMessage = ref('')
const fileInput = ref<HTMLInputElement | null>(null)

const jobs = computed(() => batchJobStore.jobs)
const currentJob = computed(() => batchJobStore.currentJob)

const form = reactive({
  job_type: 'novel' as 'novel' | 'material',
  options: '',
})

const statusBadge = (status: string) => {
  switch (status) {
    case 'completed':
      return 'bg-green-50 text-green-700 border-green-100'
    case 'failed':
      return 'bg-rose-50 text-rose-600 border-rose-100'
    case 'processing':
      return 'bg-yellow-50 text-yellow-700 border-yellow-100'
    case 'canceled':
      return 'bg-slate-200 text-slate-600 border-slate-300'
    default:
      return 'bg-slate-50 text-slate-600 border-slate-200'
  }
}

const formatDate = (value: string | undefined) => {
  if (!value) return '--'
  return new Date(value).toLocaleString()
}

const progressPercent = (job: { total_items: number; processed_items: number }) => {
  if (!job.total_items) return 0
  return Math.min(100, Math.round((job.processed_items / job.total_items) * 100))
}

const refreshJobs = async () => {
  await batchJobStore.fetchJobs()
  if (!selectedJobId.value && jobs.value.length) {
    await selectJob(jobs.value[0].id)
  }
}

const selectJob = async (jobId: number) => {
  selectedJobId.value = jobId
  await batchJobStore.fetchJob(jobId)
}

const openCreateModal = () => {
  form.job_type = 'novel'
  form.options = ''
  showCreateModal.value = true
}

const closeCreateModal = () => {
  showCreateModal.value = false
}

const handleCreateJob = async () => {
  creatingJob.value = true
  try {
    let options: Record<string, any> | undefined = undefined
    if (form.options.trim()) {
      options = JSON.parse(form.options)
    }
    const job = await batchJobStore.createJob({
      job_type: form.job_type,
      target_options: options,
    })
    closeCreateModal()
    await selectJob(job.id)
  } catch (error) {
    errorMessage.value = error instanceof Error ? error.message : '建立任務失敗，請檢查 JSON 格式'
    setTimeout(() => (errorMessage.value = ''), 4000)
  } finally {
    creatingJob.value = false
  }
}

const handleCancelJob = async (jobId: number) => {
  if (!confirm('確定要取消這個任務嗎？尚未處理的檔案將停止。')) return
  await batchJobStore.cancelJob(jobId)
  await selectJob(jobId)
}

const handleFileSelection = async (event: Event) => {
  if (!selectedJobId.value) return
  const input = event.target as HTMLInputElement
  if (!input.files || !input.files.length) return
  for (const file of Array.from(input.files)) {
    try {
      await batchJobStore.addItem(selectedJobId.value, file)
    } catch (error) {
      errorMessage.value = error instanceof Error ? error.message : '新增檔案失敗'
      setTimeout(() => (errorMessage.value = ''), 4000)
      break
    }
  }
  if (fileInput.value) {
    fileInput.value.value = ''
  }
}

onMounted(async () => {
  await refreshJobs()
})

watch(
  () => batchJobStore.error,
  (val) => {
    if (val) {
      errorMessage.value = val
      setTimeout(() => (errorMessage.value = ''), 4000)
    }
  },
)
</script>
