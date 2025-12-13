<template>
  <div class="bg-white border border-gray-200 rounded-lg shadow p-4 space-y-3">
    <div class="flex items-start justify-between gap-3">
      <div class="space-y-1">
        <p class="text-sm font-semibold text-gray-700">{{ title }}</p>
        <p class="text-xs text-gray-500">{{ description }}</p>
      </div>
      <button
        v-if="onReload"
        class="px-3 py-1 text-xs border border-gray-300 rounded-md bg-white hover:bg-gray-50 text-gray-700"
        :disabled="loading"
        @click="onReload"
      >
        {{ loading ? '載入中…' : '重新整理' }}
      </button>
    </div>

    <div class="grid grid-cols-2 gap-3 text-sm">
      <div class="flex items-center gap-2">
        <span class="inline-flex h-8 w-8 items-center justify-center rounded-full bg-indigo-50 text-indigo-700 font-semibold">
          {{ documents ?? '—' }}
        </span>
        <div>
          <p class="text-gray-600">文件數</p>
          <p class="text-xs text-gray-400">已導入的索引文件</p>
        </div>
      </div>
      <div class="flex items-center gap-2">
        <span class="inline-flex h-8 w-8 items-center justify-center rounded-full bg-emerald-50 text-emerald-700 font-semibold">
          {{ chunks ?? '—' }}
        </span>
        <div>
          <p class="text-gray-600">Chunks</p>
          <p class="text-xs text-gray-400">分片總數</p>
        </div>
      </div>
    </div>

    <div v-if="error" class="text-xs text-red-500">錯誤：{{ error }}</div>
    <div v-else class="text-xs text-gray-500">
      <slot />
    </div>
  </div>
</template>

<script setup lang="ts">
defineProps<{
  title: string
  description: string
  documents: number
  chunks: number
  loading?: boolean
  error?: string | null
  onReload?: () => void
}>()
</script>
