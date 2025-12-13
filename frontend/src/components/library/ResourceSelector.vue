<template>
  <div v-if="open" class="fixed inset-0 z-50 flex items-center justify-center">
    <div class="absolute inset-0 bg-slate-900/50" @click="$emit('close')"></div>
    <div class="relative bg-white rounded-2xl shadow-2xl w-full max-w-3xl p-6 space-y-4">
      <header class="flex items-center justify-between">
        <div>
          <h3 class="text-lg font-semibold text-slate-900">從資源庫添加</h3>
          <p class="text-xs text-slate-500">勾選資源並指定專案，即可快速複用既有設定。</p>
        </div>
        <button class="text-slate-500 hover:text-slate-700" @click="$emit('close')">✕</button>
      </header>

      <div class="space-y-3 text-sm text-slate-600">
        <label class="flex items-center gap-2">
          <span>選擇專案：</span>
          <select
            v-model="selectedProjectId"
            class="border border-slate-200 rounded px-2 py-1 text-sm"
            :disabled="projectLocked || projects.length === 0"
          >
            <option v-if="projects.length === 0" value="">尚無專案</option>
            <option v-for="project in projects" :key="project.id" :value="project.id">
              {{ project.title }}
            </option>
          </select>
          <span v-if="loadingProjects" class="text-xs text-slate-400">載入專案中...</span>
        </label>
        <p v-if="projectError" class="text-xs text-rose-500">{{ projectError }}</p>
        <p v-else-if="noProjectsAvailable" class="text-xs text-slate-400">
          尚未建立任何專案，請先到小說工作台創建專案再進行關聯。
        </p>
      </div>

      <div class="flex gap-4">
        <aside class="w-40 border-r border-slate-100">
          <button
            v-for="tab in tabs"
            :key="tab.value"
            class="w-full text-left px-3 py-2 rounded-lg text-sm"
            :class="activeTab === tab.value ? 'bg-slate-100 text-slate-900' : 'text-slate-500 hover:bg-slate-50'"
            @click="switchTab(tab.value)"
          >
            {{ tab.label }}
          </button>
        </aside>
        <section class="flex-1 space-y-4">
          <div class="flex items-center gap-3 text-sm">
            <label class="flex items-center gap-2 text-slate-500">
              <span>連結模式：</span>
              <select v-model="linkMode" class="border border-slate-200 rounded px-2 py-1 text-sm">
                <option value="reference">引用（同步更新）</option>
                <option value="copy">複製（獨立副本）</option>
              </select>
            </label>
            <button class="px-3 py-2 text-xs bg-slate-100 rounded-lg" @click="refresh">重新整理</button>
          </div>
          <div class="max-h-80 overflow-auto border border-slate-100 rounded-xl p-3 space-y-2">
            <label
              v-for="item in activeList"
              :key="`sel-${activeTab}-${item.id}`"
              class="flex items-center gap-2 text-sm text-slate-600"
            >
              <input type="checkbox" :value="item.id" v-model="selectedIds" />
              <span>{{ item.name }}</span>
            </label>
            <p v-if="activeList.length === 0" class="text-sm text-slate-400 text-center py-6">
              尚無資料，請先在資源庫建立。
            </p>
          </div>
        </section>
      </div>

      <footer class="flex justify-between items-center pt-2">
        <p class="text-xs text-slate-400">
          <template v-if="canSubmit">已選 {{ selectedIds.length }} 項，將添加至所選專案。</template>
          <template v-else>請先選擇專案與資源項目</template>
        </p>
        <div class="flex gap-3">
          <button class="px-4 py-2 text-sm text-slate-500 hover:text-slate-700" @click="$emit('close')">取消</button>
          <button
            class="px-4 py-2 text-sm rounded-lg bg-indigo-600 text-white disabled:opacity-50"
            :disabled="!canSubmit"
            @click="confirm"
          >
            添加
          </button>
        </div>
      </footer>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref, watch } from 'vue'
import { useResourceLibraryStore } from '@/stores/resourceLibrary'
import { NovelAPI, type NovelProjectSummary } from '@/api/novel'
import type { ResourceType } from '@/api/resourceLibrary'

type SelectionPreset = {
  type: ResourceType
  ids: number[]
}

const props = defineProps<{
  open: boolean
  projectId?: string
  initialSelection?: SelectionPreset | null
}>()

const emit = defineEmits<{
  (e: 'close'): void
  (e: 'linked'): void
}>()

const store = useResourceLibraryStore()
type ResourceTab = ResourceType

const tabs = [
  { label: '角色庫', value: 'character' },
  { label: '世界觀庫', value: 'world_setting' },
  { label: '事件庫', value: 'event' },
  { label: '組織庫', value: 'organization' },
  { label: '神器庫', value: 'artifact' },
] as const satisfies ReadonlyArray<{ label: string; value: ResourceTab }>

const activeTab = ref<ResourceTab>('character')
const linkMode = ref<'copy' | 'reference'>('reference')
const selectedIdsMap = reactive<Record<ResourceType, number[]>>({
  character: [],
  world_setting: [],
  event: [],
  organization: [],
  artifact: [],
})
const projects = ref<NovelProjectSummary[]>([])
const loadingProjects = ref(false)
const projectError = ref<string | null>(null)
const selectedProjectId = ref<string | null>(props.projectId ?? null)

const projectLocked = computed(() => Boolean(props.projectId))
const noProjectsAvailable = computed(() => !projectLocked.value && !loadingProjects.value && projects.value.length === 0 && !projectError.value)

type NamedResource = { id: number; name: string }

const getResourcesByType = (type: ResourceType): NamedResource[] => {
  switch (type) {
    case 'character':
      return store.characters
    case 'world_setting':
      return store.worldSettings
    case 'event':
      return store.events
    case 'organization':
      return store.organizations
    case 'artifact':
      return store.artifacts
    default:
      return []
  }
}

const activeList = computed<NamedResource[]>(() => getResourcesByType(activeTab.value))

const selectedIds = computed<number[]>({
  get: () => selectedIdsMap[activeTab.value],
  set: (value) => {
    selectedIdsMap[activeTab.value] = value
  },
})

const canSubmit = computed(() => Boolean(selectedProjectId.value) && selectedIds.value.length > 0 && !projectError.value && !noProjectsAvailable.value)

const loadProjects = async () => {
  if (projectLocked.value) {
    projectError.value = null
    return
  }
  loadingProjects.value = true
  projectError.value = null
  try {
    projects.value = await NovelAPI.getAllNovels()
    if (!selectedProjectId.value && projects.value.length) {
      selectedProjectId.value = projects.value[0].id
    }
  } catch (error) {
    console.error('載入專案列表失敗', error)
    projectError.value = '無法載入專案列表，請稍後再試'
    selectedProjectId.value = null
  } finally {
    loadingProjects.value = false
  }
}

const refresh = () => {
  store.fetchAll(store.filters)
}

const applyInitialSelection = () => {
  Object.keys(selectedIdsMap).forEach((key) => {
    selectedIdsMap[key as ResourceType] = []
  })
  const preset = props.initialSelection
  if (preset && preset.ids?.length) {
    activeTab.value = preset.type
    selectedIdsMap[preset.type] = [...preset.ids]
  }
}

const switchTab = (tab: ResourceTab) => {
  activeTab.value = tab
}

watch(
  () => props.open,
  async (isOpen) => {
    if (isOpen) {
      if (!store.hasData) {
        await store.fetchAll(store.filters)
      }
      await loadProjects()
      applyInitialSelection()
    } else {
      Object.keys(selectedIdsMap).forEach((key) => {
        selectedIdsMap[key as ResourceType] = []
      })
      if (!projectLocked.value) {
        selectedProjectId.value = projects.value.length ? projects.value[0].id : null
      }
    }
  }
)

watch(
  () => props.projectId,
  (newId) => {
    if (newId) {
      selectedProjectId.value = newId
    }
  }
)

watch(
  () => props.initialSelection,
  () => {
    if (props.open) {
      applyInitialSelection()
    }
  }
)

const confirm = async () => {
  if (!selectedProjectId.value || !selectedIds.value.length) {
    projectError.value = '請先選擇專案與資源'
    return
  }
  projectError.value = null
  try {
    await Promise.all(
      selectedIds.value.map((id) =>
        store.linkResource({
          project_id: selectedProjectId.value as string,
          resource_type: activeTab.value,
          resource_id: id,
          link_mode: linkMode.value,
        })
      )
    )
    Object.keys(selectedIdsMap).forEach((key) => {
      selectedIdsMap[key as ResourceType] = []
    })
    emit('linked')
    emit('close')
  } catch (error) {
    console.error('連結資源失敗', error)
    projectError.value = error instanceof Error ? error.message : '連結資源失敗，請稍後再試'
  }
}
</script>
