<template>
  <div class="border border-slate-100 rounded-2xl p-3 shadow-sm hover:shadow transition">
    <div class="flex items-start justify-between">
      <div>
        <h3 class="text-base font-semibold text-slate-900">{{ setting.name }}</h3>
        <p class="text-xs text-slate-500">{{ setting.technology_level || '未設定技術層級' }}</p>
      </div>
      <span class="text-xs px-2 py-0.5 rounded-full"
        :class="setting.is_public ? 'bg-green-100 text-green-700' : 'bg-slate-100 text-slate-600'">
        {{ setting.is_public ? '公共' : '私人' }}
      </span>
    </div>

    <p class="text-sm text-slate-600 mt-2 line-clamp-3">{{ setting.description || '暫無描述' }}</p>
    <div class="flex flex-wrap gap-2 mt-3">
      <span
        v-for="tag in setting.tags || []"
        :key="tag"
        class="text-xs bg-slate-100 text-slate-600 px-2 py-0.5 rounded-full"
      >
        {{ tag }}
      </span>
    </div>

    <div class="flex items-center gap-2 mt-4">
      <button class="text-xs text-indigo-600 hover:underline" @click="$emit('edit', setting)">
        編輯
      </button>
      <button class="text-xs text-rose-500 hover:underline" @click="$emit('delete', setting)">
        刪除
      </button>
      <button class="text-xs text-slate-500 hover:underline" @click="$emit('link', setting)">
        加入專案
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import type { GlobalWorldSetting } from '@/api/resourceLibrary'

defineProps<{
  setting: GlobalWorldSetting
}>()

defineEmits<{
  (e: 'edit', setting: GlobalWorldSetting): void
  (e: 'delete', setting: GlobalWorldSetting): void
  (e: 'link', setting: GlobalWorldSetting): void
}>()
</script>
