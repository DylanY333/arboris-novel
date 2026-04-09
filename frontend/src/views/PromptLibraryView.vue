<template>
  <div class="p-6 space-y-4">
    <h1 class="text-2xl font-bold text-gray-800">Prompt Library</h1>
    <p class="text-sm text-gray-500">查看/管理模組化提示詞（骨架占位，待接後端）。</p>
    <div class="bg-white shadow rounded-lg p-4 border border-gray-200">
      <button
        class="px-3 py-2 bg-indigo-600 text-white rounded-md text-sm"
        @click="load"
      >
        載入模組列表
      </button>
      <div v-if="store.loading" class="text-sm text-gray-500 mt-2">載入中...</div>
      <div v-if="store.error" class="text-sm text-red-500 mt-2">{{ store.error }}</div>
      <ul class="mt-3 list-disc list-inside text-sm text-gray-700">
        <li v-for="item in store.modules" :key="item.module_id">
          <span class="font-medium">{{ item.name }}</span>
          <span class="text-gray-500 ml-2">({{ item.module_id }})</span>
        </li>
        <li v-if="!store.modules.length" class="text-gray-400">暫無資料</li>
      </ul>
    </div>
  </div>
</template>

<script setup lang="ts">
import { usePromptModuleStore } from '@/stores/promptModules'

const store = usePromptModuleStore()
const load = () => store.fetchModules()
</script>
