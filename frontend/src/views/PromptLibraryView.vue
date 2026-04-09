<template>
  <div class="p-6 space-y-4">
    <h1 class="text-2xl font-bold text-gray-800">Prompt Library</h1>
    <p class="text-sm text-gray-500">模組載入 → 預覽 → 套用到 Chat Assistant。</p>

    <div class="bg-white shadow rounded-lg p-4 border border-gray-200 space-y-3">
      <div class="flex flex-wrap items-end gap-3">
        <label class="text-xs text-gray-600">
          分類
          <input v-model="category" class="mt-1 w-48 border rounded px-2 py-1 text-sm" placeholder="例如 outline" />
        </label>
        <label class="text-xs text-gray-600">
          Project ID（可選）
          <input v-model="projectId" class="mt-1 w-56 border rounded px-2 py-1 text-sm" placeholder="帶入 chat assistant" />
        </label>
        <label class="text-xs text-gray-600">
          Chapter ID（可選）
          <input v-model="chapterId" class="mt-1 w-40 border rounded px-2 py-1 text-sm" placeholder="數字" />
        </label>
        <button class="px-3 py-2 bg-indigo-600 text-white rounded-md text-sm" @click="load">
          載入模組
        </button>
      </div>

      <div v-if="store.loading" class="text-sm text-gray-500">載入中...</div>
      <div v-if="store.error" class="text-sm text-red-500">{{ store.error }}</div>

      <div class="grid gap-3 lg:grid-cols-[minmax(280px,420px)_1fr]">
        <div class="border rounded-md">
          <div class="px-3 py-2 border-b text-xs font-semibold text-gray-600">模組列表</div>
          <div class="max-h-96 overflow-auto">
            <button
              v-for="item in store.modules"
              :key="item.module_id"
              class="w-full text-left px-3 py-2 border-b last:border-b-0 hover:bg-indigo-50"
              :class="item.module_id === store.selectedModuleId ? 'bg-indigo-50' : 'bg-white'"
              @click="store.selectModule(item.module_id)"
            >
              <div class="text-sm font-medium text-gray-800">{{ item.name }}</div>
              <div class="text-xs text-gray-500">{{ item.module_id }}</div>
            </button>
            <div v-if="!store.modules.length" class="px-3 py-4 text-sm text-gray-400">暫無資料</div>
          </div>
        </div>

        <div class="border rounded-md p-3 space-y-3">
          <div v-if="selectedModule" class="space-y-2">
            <div>
              <div class="text-sm font-semibold text-gray-800">{{ selectedModule.name }}</div>
              <div class="text-xs text-gray-500">
                {{ selectedModule.module_id }} · {{ selectedModule.category || 'uncategorized' }}
              </div>
            </div>
            <pre class="text-xs whitespace-pre-wrap bg-gray-50 border rounded p-2 max-h-48 overflow-auto">{{ selectedModule.prompt || '(no prompt body)' }}</pre>
            <div>
              <div class="text-xs font-semibold text-gray-700 mb-1">套用草稿（可編輯）</div>
              <textarea v-model="draftMessage" rows="8" class="w-full border rounded px-2 py-2 text-xs" />
            </div>
            <div class="flex flex-wrap gap-2">
              <button class="px-3 py-2 bg-gray-100 border rounded text-sm" @click="resetDraft">重置草稿</button>
              <button class="px-3 py-2 bg-emerald-600 text-white rounded text-sm" @click="copyDraft">複製草稿</button>
              <button class="px-3 py-2 bg-indigo-600 text-white rounded text-sm" @click="applyToChatAssistant">套用到 Chat Assistant</button>
            </div>
            <p v-if="applyNotice" class="text-xs text-emerald-700">{{ applyNotice }}</p>
          </div>
          <div v-else class="text-sm text-gray-400">請先選擇模組</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { buildPromptModuleDraft } from '@/api/promptModules'
import { usePromptModuleStore } from '@/stores/promptModules'

const router = useRouter()
const store = usePromptModuleStore()

const category = ref('')
const projectId = ref('')
const chapterId = ref('')
const draftMessage = ref('')
const applyNotice = ref('')

const selectedModule = computed(() => store.selectedModule)

const load = async () => {
  await store.fetchModules(category.value || undefined)
}

const resetDraft = () => {
  if (!selectedModule.value) {
    draftMessage.value = ''
    return
  }
  draftMessage.value = buildPromptModuleDraft(selectedModule.value)
}

const copyDraft = async () => {
  applyNotice.value = ''
  if (!draftMessage.value.trim()) {
    applyNotice.value = '草稿為空，無法複製'
    return
  }
  try {
    await navigator.clipboard.writeText(draftMessage.value)
    applyNotice.value = '已複製草稿'
  } catch {
    applyNotice.value = '瀏覽器未允許剪貼簿，請手動複製'
  }
}

const applyToChatAssistant = async () => {
  applyNotice.value = ''
  if (!draftMessage.value.trim()) {
    applyNotice.value = '草稿為空，無法套用'
    return
  }
  const query: Record<string, string> = {
    message: draftMessage.value,
  }
  if (projectId.value.trim()) {
    query.project_id = projectId.value.trim()
  }
  if (chapterId.value.trim()) {
    query.chapter_id = chapterId.value.trim()
  }
  await router.push({ name: 'ChatAssistant', query })
}

watch(
  () => selectedModule.value?.module_id,
  () => {
    resetDraft()
  },
  { immediate: true },
)

onMounted(() => {
  void load()
})
</script>
