<template>
  <div class="p-6 space-y-4">
    <section class="rounded-2xl bg-gradient-to-r from-slate-900 via-indigo-900 to-cyan-800 px-6 py-5 text-white shadow-lg">
      <div class="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        <div class="space-y-2">
          <p class="text-xs font-semibold uppercase tracking-[0.28em] text-cyan-200">P11-A1 Chapter Lab Core</p>
          <h1 class="text-3xl font-bold">Chapter Lab Core</h1>
          <p class="max-w-2xl text-sm text-slate-100/90">
            在單一 shell 內重用既有 StoryEngine / WritingDesk surfaces，補上 snapshot index 概況，讓章節實驗入口可直接生成並檢視結果。
          </p>
        </div>
        <div class="flex flex-wrap gap-2">
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/story/context-inspector')">
            Context Inspector
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/chapter-lab/prompt-control')">
            Prompt Controls
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/batch-jobs')">
            Batch Jobs
          </button>
        </div>
      </div>
    </section>

    <section class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm space-y-3">
      <div class="flex items-center justify-between">
        <div>
          <h2 class="text-lg font-semibold text-slate-900">WritingDesk Snapshot 索引</h2>
          <p class="text-sm text-slate-600">
            前端直接讀取 snapshot index，避免 Chapter Lab 只剩生成按鈕、沒有結果落點。
          </p>
        </div>
        <button
          class="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700 hover:bg-slate-50"
          :disabled="snapshotLoading"
          @click="loadSnapshotIndex"
        >
          刷新 Snapshot
        </button>
      </div>

      <div v-if="snapshotLoading" class="text-sm text-slate-500">讀取 snapshot index 中...</div>
      <div v-else-if="snapshotError" class="text-sm text-rose-600">{{ snapshotError }}</div>
      <div
        v-else-if="snapshotIndex?.availability === 'missing'"
        class="rounded-lg border border-dashed border-slate-300 bg-slate-50 px-4 py-4 text-sm text-slate-500"
      >
        尚未生成 snapshot index；Chapter Lab shell 已就位，但目前沒有可展示的 snapshot 條目。
      </div>
      <div v-else class="grid gap-3 md:grid-cols-4">
        <div class="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3">
          <div class="text-xs text-slate-500">索引版本</div>
          <div class="mt-1 text-sm font-semibold text-slate-900">{{ snapshotIndex?.version || 'v1' }}</div>
        </div>
        <div class="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3">
          <div class="text-xs text-slate-500">Snapshot 數量</div>
          <div class="mt-1 text-sm font-semibold text-slate-900">{{ snapshotCount }}</div>
        </div>
        <div class="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3">
          <div class="text-xs text-slate-500">最新 Snapshot</div>
          <div class="mt-1 break-all text-sm font-semibold text-slate-900">
            {{ latestSnapshot?.snapshot_id?.slice(0, 24) || '無' }}
          </div>
        </div>
        <div class="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3">
          <div class="text-xs text-slate-500">來源 Task</div>
          <div class="mt-1 break-all text-sm font-semibold text-slate-900">
            {{ latestSnapshot?.producer_task_id || '無' }}
          </div>
        </div>
      </div>
    </section>

    <WritingDesk />
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'

import { WritingDeskSnapshotsAPI, type WritingDeskSnapshotIndex } from '@/api/writingdeskSnapshots'
import WritingDesk from '@/views/WritingDesk.vue'

const router = useRouter()

const snapshotIndex = ref<WritingDeskSnapshotIndex | null>(null)
const snapshotLoading = ref(false)
const snapshotError = ref<string | null>(null)

const snapshotCount = computed(() => snapshotIndex.value?.snapshots?.length ?? 0)
const latestSnapshot = computed(() => snapshotIndex.value?.snapshots?.[0] ?? null)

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

const goTo = (path: string) => {
  void router.push(path)
}

onMounted(() => {
  void loadSnapshotIndex()
})
</script>
