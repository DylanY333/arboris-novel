<template>
  <div class="p-6 sm:p-10 space-y-6">
    <header class="flex items-center justify-between">
      <div>
        <h1 class="text-2xl font-bold text-slate-900">資源庫</h1>
        <p class="text-sm text-slate-500">管理常用角色與世界觀，便於跨專案復用。</p>
      </div>
      <div class="space-x-3">
        <button class="px-4 py-2 rounded-lg bg-slate-100 text-slate-700 text-sm hover:bg-slate-200" @click="openSelector()">
          批量加入專案
        </button>
        <button class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm hover:bg-indigo-700" @click="openNewCharacter">
          新建角色
        </button>
        <button class="px-4 py-2 rounded-lg bg-slate-900 text-white text-sm hover:bg-slate-800" @click="openNewWorldSetting">
          新建世界觀
        </button>
      </div>
    </header>

    <section class="bg-white rounded-2xl shadow border border-slate-100 p-4">
      <div class="flex flex-wrap gap-4 items-center">
        <label class="text-sm text-slate-500">
          可見性：
          <select class="ml-2 border border-slate-200 rounded px-2 py-1 text-sm" v-model="visibility" @change="reload">
            <option :value="undefined">全部</option>
            <option :value="false">僅自己</option>
            <option :value="true">公共資源</option>
          </select>
        </label>
        <input
          v-model="searchKeyword"
          @keyup.enter="reload"
          type="text"
          placeholder="搜尋名稱"
          class="border border-slate-200 rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-200"
        >
        <button
          @click="reload"
          class="px-3 py-2 text-sm rounded-md bg-slate-100 text-slate-700 hover:bg-slate-200"
        >
          重新整理
        </button>
      </div>
    </section>
    <p v-if="selectorMessage" class="text-sm text-green-600 px-1">{{ selectorMessage }}</p>

    <main class="grid lg:grid-cols-2 gap-6">
      <section class="bg-white rounded-2xl shadow border border-slate-100 p-4 min-h-[320px]">
        <div class="flex items-center justify-between mb-3">
          <h2 class="text-lg font-semibold text-slate-800">角色庫</h2>
          <span class="text-sm text-slate-500">{{ store.characters.length }} 筆</span>
        </div>
        <div v-if="store.loading" class="text-center text-slate-400 text-sm py-10">
          載入中...
        </div>
        <div v-else class="space-y-3">
          <CharacterCard
            v-for="character in store.characters"
            :key="character.id"
            :character="character"
            @edit="openEditCharacter"
            @delete="confirmDelete(character)"
            @link="linkToProject(character)"
          />
          <p v-if="!store.characters.length" class="text-sm text-slate-400 text-center py-6">
            尚無角色資料
          </p>
        </div>
      </section>

      <section class="bg-white rounded-2xl shadow border border-slate-100 p-4 min-h-[320px]">
        <div class="flex items-center justify-between mb-3">
          <h2 class="text-lg font-semibold text-slate-800">世界觀庫</h2>
          <span class="text-sm text-slate-500">{{ store.worldSettings.length }} 筆</span>
        </div>
        <div v-if="store.loading" class="text-center text-slate-400 text-sm py-10">
          載入中...
        </div>
        <div v-else class="space-y-3">
          <WorldSettingCard
            v-for="setting in store.worldSettings"
            :key="setting.id"
            :setting="setting"
            @edit="openEditWorldSetting"
            @delete="confirmDeleteWorld(setting)"
            @link="linkWorldToProject(setting)"
          />
          <p v-if="!store.worldSettings.length" class="text-sm text-slate-400 text-center py-6">
            尚無世界觀資料
          </p>
        </div>
      </section>
    </main>

    <div v-if="isCharacterModalOpen" class="fixed inset-0 bg-slate-900/30 backdrop-blur-sm flex items-center justify-center z-50">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-lg p-6 space-y-4">
        <header class="flex items-center justify-between">
          <h3 class="text-lg font-semibold text-slate-900">{{ editingCharacterId ? '編輯角色' : '新建角色' }}</h3>
          <button class="text-slate-500 hover:text-slate-700" @click="closeCharacterModal">✕</button>
        </header>
        <CharacterEditor v-model="characterDraft" />
        <footer class="flex justify-end gap-3 pt-4 border-t border-slate-100">
          <button class="px-3 py-2 text-sm text-slate-500 hover:text-slate-700" @click="closeCharacterModal">取消</button>
          <button
            class="px-4 py-2 text-sm rounded-lg bg-indigo-600 text-white hover:bg-indigo-700 disabled:opacity-50"
            @click="saveCharacter"
            :disabled="!characterDraft.name"
          >
            {{ editingCharacterId ? '儲存' : '建立' }}
          </button>
        </footer>
      </div>
    </div>
    <div v-if="isWorldModalOpen" class="fixed inset-0 bg-slate-900/30 backdrop-blur-sm flex items-center justify-center z-50">
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-lg p-6 space-y-4">
        <header class="flex items-center justify-between">
          <h3 class="text-lg font-semibold text-slate-900">{{ editingWorldId ? '編輯世界觀' : '新建世界觀' }}</h3>
          <button class="text-slate-500 hover:text-slate-700" @click="closeWorldModal">✕</button>
        </header>
        <WorldSettingEditor v-model="worldDraft" />
        <footer class="flex justify-end gap-3 pt-4 border-t border-slate-100">
          <button class="px-3 py-2 text-sm text-slate-500 hover:text-slate-700" @click="closeWorldModal">取消</button>
          <button
            class="px-4 py-2 text-sm rounded-lg bg-indigo-600 text-white hover:bg-indigo-700 disabled:opacity-50"
            @click="saveWorldSetting"
            :disabled="!worldDraft.name"
          >
            {{ editingWorldId ? '儲存' : '建立' }}
          </button>
        </footer>
      </div>
    </div>
  </div>
  <ResourceSelector
    :open="isSelectorOpen"
    :initial-selection="selectorInitialSelection || undefined"
    @close="closeSelector"
    @linked="handleSelectorLinked"
  />
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useResourceLibraryStore } from '@/stores/resourceLibrary'
import CharacterCard from '@/components/library/CharacterCard.vue'
import CharacterEditor from '@/components/library/CharacterEditor.vue'
import WorldSettingCard from '@/components/library/WorldSettingCard.vue'
import WorldSettingEditor from '@/components/library/WorldSettingEditor.vue'
import ResourceSelector from '@/components/library/ResourceSelector.vue'
import type {
  GlobalCharacter,
  GlobalCharacterPayload,
  GlobalWorldSetting,
  GlobalWorldSettingPayload,
  ResourceType,
} from '@/api/resourceLibrary'

const store = useResourceLibraryStore()
type SelectionPreset = { type: ResourceType; ids: number[] }
const visibility = ref<boolean | undefined>(undefined)
const searchKeyword = ref('')

const isCharacterModalOpen = ref(false)
const editingCharacterId = ref<number | null>(null)
const characterDraft = ref<GlobalCharacterPayload>({
  name: '',
  identity: '',
  personality: '',
  goals: '',
  abilities: '',
  tags: [],
  is_public: false,
})

const reload = () => {
  store.fetchAll({ is_public: visibility.value, search: searchKeyword.value || undefined })
}

const openSelector = (preset?: SelectionPreset | null) => {
  selectorInitialSelection.value = preset ?? null
  isSelectorOpen.value = true
}

const closeSelector = () => {
  isSelectorOpen.value = false
}

const handleSelectorLinked = () => {
  selectorMessage.value = '資源已成功加入專案'
  setTimeout(() => {
    selectorMessage.value = ''
  }, 3000)
}

const openNewCharacter = () => {
  editingCharacterId.value = null
  characterDraft.value = {
    name: '',
    identity: '',
    personality: '',
    goals: '',
    abilities: '',
    tags: [],
    is_public: false,
  }
  isCharacterModalOpen.value = true
}

const openEditCharacter = (character: GlobalCharacter) => {
  editingCharacterId.value = character.id
  characterDraft.value = {
    name: character.name,
    identity: character.identity || '',
    personality: character.personality || '',
    goals: character.goals || '',
    abilities: character.abilities || '',
    tags: character.tags || [],
    is_public: character.is_public,
  }
  isCharacterModalOpen.value = true
}

const closeCharacterModal = () => {
  isCharacterModalOpen.value = false
}

const saveCharacter = async () => {
  if (!characterDraft.value.name) return
  if (editingCharacterId.value) {
    await store.updateCharacter(editingCharacterId.value, characterDraft.value)
  } else {
    await store.createCharacter(characterDraft.value)
  }
  closeCharacterModal()
}

const confirmDelete = async (character: GlobalCharacter) => {
  if (confirm(`確認刪除角色「${character.name}」？`)) {
    await store.deleteCharacter(character.id)
  }
}

const linkToProject = (character: GlobalCharacter) => {
  openSelector({ type: 'character', ids: [character.id] })
}

const isWorldModalOpen = ref(false)
const editingWorldId = ref<number | null>(null)
const worldDraft = ref<GlobalWorldSettingPayload>({
  name: '',
  description: '',
  core_rules: '',
  technology_level: '',
  tags: [],
  is_public: false,
})

const isSelectorOpen = ref(false)
const selectorInitialSelection = ref<SelectionPreset | null>(null)
const selectorMessage = ref('')

const openNewWorldSetting = () => {
  editingWorldId.value = null
  worldDraft.value = {
    name: '',
    description: '',
    core_rules: '',
    technology_level: '',
    tags: [],
    is_public: false,
  }
  isWorldModalOpen.value = true
}

const openEditWorldSetting = (setting: GlobalWorldSetting) => {
  editingWorldId.value = setting.id
  worldDraft.value = {
    name: setting.name,
    description: setting.description || '',
    core_rules: setting.core_rules || '',
    technology_level: setting.technology_level || '',
    tags: setting.tags || [],
    is_public: setting.is_public,
  }
  isWorldModalOpen.value = true
}

const closeWorldModal = () => {
  isWorldModalOpen.value = false
}

const saveWorldSetting = async () => {
  if (!worldDraft.value.name) return
  if (editingWorldId.value) {
    await store.updateWorldSetting(editingWorldId.value, worldDraft.value)
  } else {
    await store.createWorldSetting(worldDraft.value)
  }
  closeWorldModal()
}

const confirmDeleteWorld = async (setting: GlobalWorldSetting) => {
  if (confirm(`確認刪除世界觀「${setting.name}」？`)) {
    await store.deleteWorldSetting(setting.id)
  }
}

const linkWorldToProject = (setting: GlobalWorldSetting) => {
  openSelector({ type: 'world_setting', ids: [setting.id] })
}

onMounted(() => {
  if (!store.hasData) {
    reload()
  }
})
</script>
