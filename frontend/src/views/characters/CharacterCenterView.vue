<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import CharacterProfileForm from '@/components/characters/CharacterProfileForm.vue'
import { useCharacterProfilesStore, type CharacterProfile } from '@/stores/characterProfiles'
import { useCharacterCitafStore } from '@/stores/characterCitaf'

const store = useCharacterProfilesStore()
const citafStore = useCharacterCitafStore()
const creatingNew = ref(false)
const actionMessage = ref<string | null>(null)
const copyMessage = ref<string | null>(null)
const router = useRouter()
const route = useRoute()
type CitafSectionKey = 'identity' | 'drives' | 'contradictions' | 'voice'

const activeTab = ref<'profile' | 'citaf'>('profile')
const expandedSections = ref<Record<CitafSectionKey, boolean>>({
  identity: true,
  drives: true,
  contradictions: true,
  voice: true,
})
const lastCharacterId = ref<string | null>(null)

const selectedId = computed(() => store.currentProfile?.id ?? null)

const searchTerm = ref('')
const filterProject = ref('')
const filterNovel = ref('')
const sortKey = ref<'name' | 'created_at' | 'updated_at'>('name')
const sortDir = ref<'asc' | 'desc'>('asc')

const filteredProfiles = computed(() => {
  const keyword = searchTerm.value.trim().toLowerCase()
  const projectFilter = filterProject.value.trim().toLowerCase()
  const novelFilter = filterNovel.value.trim().toLowerCase()

  const matchesKeyword = (profile: CharacterProfile) => {
    if (!keyword) return true
    const sources = [
      profile.name ?? '',
      profile.project_id ?? '',
      profile.novel_id ?? '',
      profile.tags?.join(',') ?? '',
    ]
    return sources.some(val => val.toLowerCase().includes(keyword))
  }

  const list = store.profiles
    .slice()
    .filter(profile => matchesKeyword(profile))
    .filter(profile => {
      if (!projectFilter) return true
      return (profile.project_id ?? '').toLowerCase().includes(projectFilter)
    })
    .filter(profile => {
      if (!novelFilter) return true
      return (profile.novel_id ?? '').toLowerCase().includes(novelFilter)
    })

  const dir = sortDir.value === 'asc' ? 1 : -1
  const timeValue = (dateStr?: string) => (dateStr ? new Date(dateStr).getTime() : 0)

  list.sort((a, b) => {
    if (sortKey.value === 'created_at') {
      const diff = (timeValue(a.created_at) - timeValue(b.created_at)) * dir
      if (diff !== 0) return diff
    } else if (sortKey.value === 'updated_at') {
      const diff = (timeValue(a.updated_at) - timeValue(b.updated_at)) * dir
      if (diff !== 0) return diff
    }

    // 若後端尚未提供時間欄位，暫以名稱排序作為 fallback
    const nameA = (a.name ?? '').toLowerCase()
    const nameB = (b.name ?? '').toLowerCase()
    return nameA.localeCompare(nameB) * dir
  })

  return list
})

const startCreate = () => {
  creatingNew.value = true
  actionMessage.value = null
  citafStore.setTargetCharacter(null)
  citafStore.resetCitafState()
  store.currentProfile = {
    name: '',
    project_id: '',
    novel_id: '',
    identity_core: null,
    psychology: null,
    voice: null,
    citaf: null,
    tags: [],
  }
}

const selectProfile = async (profile: CharacterProfile) => {
  if (!profile.id) return
  creatingNew.value = false
  actionMessage.value = null
  citafStore.setTargetCharacter(profile.id)
  citafStore.resetCitafState()
  await store.fetchProfileById(profile.id)
}

const handleSave = async () => {
  if (!store.currentProfile?.name?.trim()) {
    actionMessage.value = '請填寫角色名稱'
    return
  }
  actionMessage.value = null

  if (creatingNew.value || !store.currentProfile.id) {
    const { id: _ignored, ...payload } = store.currentProfile
    const created = await store.createProfile(payload)
    if (created?.id) {
      creatingNew.value = false
      actionMessage.value = '已新增角色'
      await store.fetchProfiles()
      await store.fetchProfileById(created.id)
    }
    return
  }

  const updated = await store.updateProfile(store.currentProfile.id, store.currentProfile)
  if (updated) {
    actionMessage.value = '已更新角色'
  }
}

const handleDelete = async () => {
  if (!store.currentProfile?.id) return
  if (!confirm('確定要刪除此角色嗎？')) return
  const removed = await store.deleteProfile(store.currentProfile.id)
  if (removed) {
    creatingNew.value = false
    actionMessage.value = '已刪除角色'
    citafStore.setTargetCharacter(null)
    citafStore.resetCitafState()
    await store.fetchProfiles()
  }
}

const refreshList = () => store.fetchProfiles()

const previewTags = (profile: CharacterProfile) =>
  profile.tags?.length ? profile.tags.slice(0, 3).join('、') : '—'

const goToAnalyzer = () => {
  if (!store.currentProfile?.id) return
  router.push({
    name: 'CharacterAnalyzer',
    query: { characterId: store.currentProfile.id },
  })
}

const loadContextForCurrent = () => {
  const id = store.currentProfile?.id
  if (!id) return
  void store.fetchCharacterContext(id)
}

const copyContextToClipboard = async () => {
  const ctx = store.lastContext
  if (!ctx?.context_text) return
  try {
    if (navigator.clipboard?.writeText) {
      await navigator.clipboard.writeText(ctx.context_text)
      copyMessage.value = '已複製到剪貼簿'
    } else {
      copyMessage.value = '瀏覽器不支援自動複製，請手動選取文本'
    }
  } catch (err) {
    copyMessage.value = '複製失敗，請手動選取文本'
  }
  window.setTimeout(() => {
    copyMessage.value = null
  }, 3000)
}

const syncFromQuery = () => {
  const queryId = route.query.characterId
  if (typeof queryId !== 'string' || !queryId.trim()) return
  if (queryId === store.currentProfile?.id) return
  store.fetchProfileById(queryId)
}

const fillCitafTextFromProfile = () => {
  const profile = store.currentProfile
  if (!profile) return
  const parts: string[] = []
  if (profile.name) parts.push(`Name: ${profile.name}`)
  if (profile.identity_core) parts.push(`Identity: ${JSON.stringify(profile.identity_core, null, 2)}`)
  if (profile.psychology) parts.push(`Psychology: ${JSON.stringify(profile.psychology, null, 2)}`)
  if (profile.voice) parts.push(`Voice: ${JSON.stringify(profile.voice, null, 2)}`)
  if (profile.citaf) parts.push(`CITAF: ${JSON.stringify(profile.citaf, null, 2)}`)
  if (profile.tags?.length) parts.push(`Tags: ${profile.tags.join(', ')}`)
  citafStore.setSourceText(parts.join('\n\n'))
}

const clearCitafText = () => citafStore.setSourceText('')

const startCitafAnalysis = async () => {
  await citafStore.runCitafAnalysis({ characterName: store.currentProfile?.name || null })
}

const applyPatchForCurrent = async () => {
  await citafStore.applyPatchToCurrentCharacter()
  if (citafStore.lastApplyResult?.success && store.currentProfile?.id) {
    await store.fetchProfileById(store.currentProfile.id)
  }
}

const patchedProfilePreview = computed(() => {
  const patch = citafStore.patchSuggestion?.patch
  if (!patch) return null
  const current = store.currentProfile
  return {
    identity_core: patch.identity_core ?? current?.identity_core ?? null,
    psychology: patch.psychology ?? current?.psychology ?? null,
    voice: patch.voice ?? current?.voice ?? null,
    citaf: patch.citaf ?? current?.citaf ?? null,
    tags: patch.tags ?? current?.tags ?? [],
  }
})

const patchSummary = computed(() => {
  const patch = citafStore.patchSuggestion?.patch
  if (!patch) return ''
  const sections: string[] = []
  if (patch.identity_core) sections.push('身份核心')
  if (patch.psychology) sections.push('心理')
  if (patch.voice) sections.push('聲音')
  if (patch.citaf) sections.push('CITAF')
  if (patch.tags?.length) sections.push('標籤')
  return sections.join('、')
})

const patchDiffSections = computed(() => {
  const preview = patchedProfilePreview.value
  if (!preview) return []
  const current = store.currentProfile
  return [
    {
      key: 'identity_core',
      label: '身份核心',
      before: current?.identity_core ?? null,
      after: preview.identity_core,
    },
    {
      key: 'psychology',
      label: '心理',
      before: current?.psychology ?? null,
      after: preview.psychology,
    },
    {
      key: 'voice',
      label: '聲音',
      before: current?.voice ?? null,
      after: preview.voice,
    },
    {
      key: 'citaf',
      label: 'CITAF',
      before: current?.citaf ?? null,
      after: preview.citaf,
    },
    {
      key: 'tags',
      label: '標籤',
      before: current?.tags ?? [],
      after: preview.tags ?? [],
    },
  ]
})

const formatValueForDisplay = (value: unknown) => {
  if (value === null || value === undefined) return '—'
  if (Array.isArray(value)) return value.join('、')
  if (typeof value === 'string') return value
  if (typeof value === 'number' || typeof value === 'boolean') return String(value)
  return JSON.stringify(value, null, 2)
}

const toggleSection = (key: CitafSectionKey) => {
  expandedSections.value[key] = !expandedSections.value[key]
}

const citafTargetLabel = computed(() => store.currentProfile?.name || store.currentProfile?.id || '')

onMounted(() => {
  store.fetchProfiles()
  syncFromQuery()
})

watch(
  () => route.query.characterId,
  () => syncFromQuery()
)

watch(
  () => store.currentProfile?.id ?? null,
  newId => {
    if (newId === lastCharacterId.value) return
    lastCharacterId.value = newId
    citafStore.setTargetCharacter(newId)
    citafStore.resetCitafState()
  }
)
</script>

<template>
  <div class="p-6 sm:p-10 bg-slate-50 min-h-screen">
    <div class="max-w-6xl mx-auto space-y-6">
      <header class="space-y-1">
        <p class="text-sm font-semibold text-indigo-600">Character · Center</p>
        <h1 class="text-3xl font-bold text-slate-800">角色中心</h1>
        <p class="text-slate-500 text-sm">
          管理角色基本資料、標籤與 CITAF 相關欄位，並可快速建立或編輯角色檔案。
        </p>
      </header>

      <div class="grid lg:grid-cols-[1.05fr,1.6fr] gap-4 items-start">
        <section class="bg-white rounded-2xl border border-slate-200 shadow-sm p-4 sm:p-5 space-y-4">
          <div class="flex items-center justify-between gap-2">
            <div>
              <p class="text-sm font-semibold text-slate-800">角色列表</p>
              <p class="text-xs text-slate-500">目前共 {{ filteredProfiles.length }} 位角色</p>
            </div>
            <div class="flex items-center gap-2">
              <button
                class="px-3 py-2 rounded-lg border border-slate-200 text-slate-700 text-sm hover:bg-slate-50 transition disabled:opacity-60 disabled:cursor-not-allowed"
                :disabled="store.loadingList"
                @click="refreshList"
              >
                重新載入
              </button>
              <button
                class="px-3 py-2 rounded-lg bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 transition"
                @click="startCreate"
              >
                新增角色
              </button>
            </div>
          </div>

          <div class="grid sm:grid-cols-2 gap-3">
            <input
              v-model="searchTerm"
              type="text"
              class="w-full rounded-xl border border-slate-200 px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              placeholder="搜尋名稱 / tags / Project / Novel…"
            />
            <div class="grid grid-cols-2 gap-2">
              <input
                v-model="filterProject"
                type="text"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                placeholder="Project 篩選"
              />
              <input
                v-model="filterNovel"
                type="text"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                placeholder="Novel 篩選"
              />
            </div>
            <div class="grid grid-cols-2 gap-2 sm:col-span-2">
              <select
                v-model="sortKey"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                <option value="name">按名稱</option>
                <option value="created_at">按建立時間</option>
                <option value="updated_at">按更新時間</option>
              </select>
              <select
                v-model="sortDir"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                <option value="asc">遞增</option>
                <option value="desc">遞減</option>
              </select>
            </div>
          </div>

          <p v-if="store.error" class="text-sm text-rose-600">{{ store.error }}</p>
          <p v-if="store.loadingList" class="text-sm text-slate-500">載入角色中…</p>
          <div v-else>
            <p v-if="!store.profiles.length" class="text-sm text-slate-500">
              目前尚未建立任何角色，請從右側新增。
            </p>
            <p v-else-if="!filteredProfiles.length" class="text-sm text-slate-500">
              沒有符合搜尋 / 篩選條件的角色，請調整條件重試。
            </p>

            <ul v-else class="space-y-2">
              <li v-for="profile in filteredProfiles" :key="profile.id ?? profile.name">
                <button
                  class="w-full text-left rounded-xl border px-4 py-3 transition hover:-translate-y-0.5"
                  :class="[
                    selectedId === profile.id ? 'border-indigo-500 bg-indigo-50 shadow-sm' : 'border-slate-200 bg-white'
                  ]"
                  @click="selectProfile(profile)"
                >
                  <div class="flex items-center justify-between">
                    <span class="text-sm font-semibold text-slate-800">
                      {{ profile.name || '未命名角色' }}
                    </span>
                    <span
                      v-if="profile.tags?.length"
                      class="text-[11px] font-semibold text-indigo-700 bg-indigo-50 rounded-full px-2 py-0.5"
                    >
                      {{ profile.tags.length }} tags
                    </span>
                  </div>
                  <div class="mt-1 text-xs text-slate-500 flex flex-wrap gap-2">
                    <span>Project: {{ profile.project_id || '—' }}</span>
                    <span>Novel: {{ profile.novel_id || '—' }}</span>
                    <span>Tags: {{ previewTags(profile) }}</span>
                  </div>
                </button>
              </li>
            </ul>
          </div>
        </section>

        <section class="bg-white rounded-2xl border border-slate-200 shadow-sm p-5 space-y-4">
          <div class="flex items-center justify-between gap-3">
            <div>
              <p class="text-sm font-semibold text-slate-800">角色詳情</p>
              <p class="text-xs text-slate-500">
                {{ store.currentProfile?.id ? '編輯已存在的角色資料' : '選擇左側列表或建立新角色' }}
              </p>
              <span v-if="store.loadingOne" class="text-xs text-slate-500">載入詳情中…</span>
            </div>
            <div class="flex items-center gap-2">
              <button
                class="px-3 py-2 rounded-lg text-sm font-semibold border transition"
                :class="[
                  activeTab === 'profile'
                    ? 'bg-indigo-600 text-white border-indigo-600'
                    : 'bg-white text-slate-700 border-slate-200 hover:bg-slate-50'
                ]"
                @click="activeTab = 'profile'"
              >
                Profile
              </button>
              <button
                class="px-3 py-2 rounded-lg text-sm font-semibold border transition"
                :class="[
                  activeTab === 'citaf'
                    ? 'bg-indigo-600 text-white border-indigo-600'
                    : 'bg-white text-slate-700 border-slate-200 hover:bg-slate-50'
                ]"
                @click="activeTab = 'citaf'"
              >
                CITAF 分析 & Patch
              </button>
            </div>
          </div>

          <p v-if="actionMessage && activeTab === 'profile'" class="text-sm text-emerald-700 font-semibold">
            {{ actionMessage }}
          </p>

          <div v-if="store.currentProfile" class="space-y-4">
            <div v-if="activeTab === 'profile'" class="space-y-3">
              <CharacterProfileForm
                v-model="store.currentProfile"
                :loading="store.saving"
                @save="handleSave"
                @delete="handleDelete"
              />
              <div class="rounded-xl border border-indigo-100 bg-indigo-50 p-4 space-y-2">
                <div class="flex items-center justify-between flex-wrap gap-3">
                  <div>
                    <p class="text-sm font-semibold text-slate-800">CITAF 分析</p>
                    <p class="text-xs text-slate-600">
                      直接在頁面內分析並套用 Patch，或開啟專用分析頁。
                    </p>
                  </div>
                  <div class="flex items-center gap-2">
                    <button
                      class="px-3 py-2 rounded-lg border border-indigo-200 text-indigo-700 text-sm font-semibold hover:bg-indigo-100 transition disabled:opacity-60 disabled:cursor-not-allowed"
                      :disabled="!store.currentProfile?.id"
                      @click="activeTab = 'citaf'"
                    >
                      切換到 CITAF Tab
                    </button>
                    <button
                      class="px-3 py-2 rounded-lg bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 transition disabled:opacity-60 disabled:cursor-not-allowed"
                      :disabled="!store.currentProfile?.id"
                      @click="goToAnalyzer"
                    >
                      獨立分析頁
                    </button>
                  </div>
                </div>
              </div>
              <section class="rounded-xl border border-slate-200 bg-slate-50 p-4 space-y-2">
                <div class="flex items-center justify-between">
                  <h3 class="text-sm font-semibold text-slate-800">角色寫作上下文</h3>
                  <div class="flex items-center gap-2">
                    <button
                      type="button"
                      class="px-3 py-2 rounded-lg border border-slate-200 text-sm font-semibold text-slate-700 hover:bg-slate-100 transition disabled:opacity-60 disabled:cursor-not-allowed"
                      :disabled="!store.currentProfile?.id || store.loadingContext"
                      @click="loadContextForCurrent"
                    >
                      {{ store.loadingContext ? '生成中…' : '生成 / 刷新' }}
                    </button>
                    <button
                      type="button"
                      class="px-3 py-2 rounded-lg bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 transition disabled:opacity-60 disabled:cursor-not-allowed"
                      :disabled="!store.lastContext?.context_text"
                      @click="copyContextToClipboard"
                    >
                      複製到剪貼簿
                    </button>
                  </div>
                </div>
                <p v-if="store.contextError" class="text-xs text-rose-600">
                  {{ store.contextError }}
                </p>
                <p v-else-if="!store.lastContext" class="text-xs text-slate-600">
                  尚未生成上下文，請點擊「生成 / 刷新」。
                </p>
                <pre
                  v-else
                  class="mt-2 max-h-64 text-xs whitespace-pre-wrap overflow-auto bg-white border border-slate-200 rounded-md p-2"
                >
{{ store.lastContext.context_text }}
                </pre>
                <p v-if="copyMessage" class="text-[11px] text-emerald-600">
                  {{ copyMessage }}
                </p>
              </section>
            </div>

            <div v-else class="space-y-4">
              <div class="rounded-xl border border-indigo-100 bg-indigo-50 p-4 flex items-center justify-between">
                <div>
                  <p class="text-sm font-semibold text-slate-800">目標角色</p>
                  <p class="text-lg font-bold text-indigo-800">
                    {{ citafTargetLabel || '請先選擇角色' }}
                  </p>
                  <p class="text-xs text-slate-600">
                    ID: {{ citafStore.targetCharacterId || '—' }}
                  </p>
                </div>
                <div class="text-right text-xs text-slate-600 space-y-1">
                  <p v-if="citafStore.isAnalyzing">分析中…</p>
                  <p v-if="citafStore.isApplying">套用中…</p>
                  <p v-if="citafStore.lastApplyResult?.success" class="text-emerald-700 font-semibold">
                    已套用最新 Patch
                  </p>
                </div>
              </div>

              <div class="rounded-xl border border-slate-200 bg-slate-50 p-4 space-y-3">
                <div class="flex items-center justify-between gap-3">
                  <div>
                    <p class="text-sm font-semibold text-slate-800">輸入文本</p>
                    <p class="text-xs text-slate-600">填入要交給 CITAF 的描述或片段</p>
                  </div>
                  <div class="flex items-center gap-2">
                    <button
                      class="px-3 py-2 rounded-lg border border-slate-200 text-sm font-semibold text-slate-700 hover:bg-white transition disabled:opacity-60 disabled:cursor-not-allowed"
                      :disabled="!store.currentProfile"
                      @click="fillCitafTextFromProfile"
                    >
                      從當前角色 Profile 讀取
                    </button>
                    <button
                      class="px-3 py-2 rounded-lg border border-slate-200 text-sm font-semibold text-slate-700 hover:bg-white transition disabled:opacity-60 disabled:cursor-not-allowed"
                      :disabled="!citafStore.sourceText"
                      @click="clearCitafText"
                    >
                      清空文本
                    </button>
                  </div>
                </div>
                <textarea
                  v-model="citafStore.sourceText"
                  rows="6"
                  class="w-full rounded-xl border border-slate-200 px-4 py-3 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  placeholder="貼上角色介紹、段落或設定，包含恐懼、夢想、掙扎、觸發點等描述。"
                ></textarea>
                <div class="flex items-center gap-3 flex-wrap">
                  <button
                    class="px-5 py-2 rounded-lg bg-indigo-600 text-white font-semibold text-sm hover:bg-indigo-700 transition disabled:opacity-60 disabled:cursor-not-allowed"
                    :disabled="!citafStore.sourceText.trim() || !citafStore.targetCharacterId || citafStore.isAnalyzing"
                    @click="startCitafAnalysis"
                  >
                    {{ citafStore.isAnalyzing ? '分析中…' : '開始分析' }}
                  </button>
                  <p class="text-xs text-slate-500">需選擇角色並提供文本</p>
                  <p v-if="!citafStore.targetCharacterId" class="text-xs text-amber-600">
                    請先選擇左側角色
                  </p>
                </div>
                <p v-if="citafStore.error && !citafStore.isApplying" class="text-sm text-rose-600">
                  {{ citafStore.error }}
                </p>
              </div>

              <div v-if="citafStore.analysisResult" class="space-y-3">
                <div class="flex items-center justify-between">
                  <h3 class="text-sm font-semibold text-slate-800">CITAF 分析結果</h3>
                  <span class="text-xs text-slate-500">identity / drives / contradictions / voice</span>
                </div>
                <div class="grid md:grid-cols-2 gap-3">
                  <div class="rounded-xl border border-slate-200 bg-white p-3 space-y-2">
                    <div class="flex items-center justify-between">
                      <p class="text-sm font-semibold text-slate-800">Identity</p>
                      <button
                        class="text-xs text-indigo-600 hover:underline"
                        type="button"
                        @click="toggleSection('identity')"
                      >
                        {{ expandedSections.identity ? '收合' : '展開' }}
                      </button>
                    </div>
                    <pre
                      v-if="expandedSections.identity"
                      class="text-xs text-slate-700 bg-slate-50 border border-slate-200 rounded-lg p-3 whitespace-pre-wrap"
                    >{{ formatValueForDisplay(citafStore.analysisResult?.identity ?? null) }}</pre>
                  </div>
                  <div class="rounded-xl border border-slate-200 bg-white p-3 space-y-2">
                    <div class="flex items-center justify-between">
                      <p class="text-sm font-semibold text-slate-800">Drives</p>
                      <button
                        class="text-xs text-indigo-600 hover:underline"
                        type="button"
                        @click="toggleSection('drives')"
                      >
                        {{ expandedSections.drives ? '收合' : '展開' }}
                      </button>
                    </div>
                    <div v-if="expandedSections.drives" class="space-y-1 text-xs text-slate-700">
                      <p><span class="font-semibold text-slate-800">Aspirations：</span>{{ (citafStore.analysisResult?.drives?.aspirations || []).join('、') || '—' }}</p>
                      <p><span class="font-semibold text-slate-800">Fears：</span>{{ (citafStore.analysisResult?.drives?.fears || []).join('、') || '—' }}</p>
                      <p><span class="font-semibold text-slate-800">Instincts：</span>{{ (citafStore.analysisResult?.drives?.instincts || []).join('、') || '—' }}</p>
                      <p><span class="font-semibold text-slate-800">Triggers：</span>{{ (citafStore.analysisResult?.drives?.triggers || []).join('、') || '—' }}</p>
                    </div>
                  </div>
                  <div class="rounded-xl border border-slate-200 bg-white p-3 space-y-2">
                    <div class="flex items-center justify-between">
                      <p class="text-sm font-semibold text-slate-800">Contradictions</p>
                      <button
                        class="text-xs text-indigo-600 hover:underline"
                        type="button"
                        @click="toggleSection('contradictions')"
                      >
                        {{ expandedSections.contradictions ? '收合' : '展開' }}
                      </button>
                    </div>
                    <ul v-if="expandedSections.contradictions" class="space-y-1 text-xs text-slate-700">
                      <li v-if="!(citafStore.analysisResult?.contradictions?.length)">
                        — 無 —
                      </li>
                      <li
                        v-for="(item, idx) in citafStore.analysisResult?.contradictions || []"
                        :key="idx"
                        class="flex items-start gap-2"
                      >
                        <span class="mt-0.5 h-2 w-2 rounded-full bg-indigo-400"></span>
                        <span>{{ item }}</span>
                      </li>
                    </ul>
                  </div>
                  <div class="rounded-xl border border-slate-200 bg-white p-3 space-y-2">
                    <div class="flex items-center justify-between">
                      <p class="text-sm font-semibold text-slate-800">Voice</p>
                      <button
                        class="text-xs text-indigo-600 hover:underline"
                        type="button"
                        @click="toggleSection('voice')"
                      >
                        {{ expandedSections.voice ? '收合' : '展開' }}
                      </button>
                    </div>
                    <pre
                      v-if="expandedSections.voice"
                      class="text-xs text-slate-700 bg-slate-50 border border-slate-200 rounded-lg p-3 whitespace-pre-wrap"
                    >{{ formatValueForDisplay(citafStore.analysisResult?.voice ?? null) }}</pre>
                  </div>
                </div>
              </div>

              <div v-if="citafStore.patchSuggestion" class="rounded-xl border border-indigo-100 bg-white p-4 space-y-3">
                <div class="flex items-center justify-between gap-3 flex-wrap">
                  <div>
                    <p class="text-sm font-semibold text-slate-800">Patch 建議</p>
                    <p class="text-xs text-slate-500">
                      涵蓋：{{ patchSummary || '—' }}
                    </p>
                  </div>
                  <button
                    class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 transition disabled:opacity-60 disabled:cursor-not-allowed"
                    :disabled="!citafStore.canApplyPatch"
                    @click="applyPatchForCurrent"
                  >
                    {{ citafStore.isApplying ? '套用中…' : '套用 Patch 到當前角色' }}
                  </button>
                </div>
                <p v-if="citafStore.lastApplyResult?.success" class="text-sm text-emerald-700 font-semibold">
                  已套用 Patch 並更新角色。
                </p>
                <p v-else-if="citafStore.lastApplyResult && !citafStore.lastApplyResult.success" class="text-sm text-rose-600">
                  {{ citafStore.lastApplyResult.message }}
                </p>

                <div v-if="patchDiffSections.length" class="grid md:grid-cols-2 gap-3">
                  <div
                    v-for="section in patchDiffSections"
                    :key="section.key"
                    class="rounded-lg border border-slate-200 bg-slate-50 p-3 space-y-2"
                  >
                    <div class="flex items-center justify-between">
                      <p class="text-sm font-semibold text-slate-800">{{ section.label }}</p>
                      <span class="text-[11px] text-slate-500">Before → After</span>
                    </div>
                    <div class="grid grid-cols-2 gap-2">
                      <pre class="text-[11px] text-slate-700 bg-white border border-slate-200 rounded-md p-2 whitespace-pre-wrap min-h-[72px]">{{ formatValueForDisplay(section.before) }}</pre>
                      <pre class="text-[11px] text-slate-700 bg-white border border-slate-200 rounded-md p-2 whitespace-pre-wrap min-h-[72px]">{{ formatValueForDisplay(section.after) }}</pre>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
          <div v-else class="rounded-xl border border-dashed border-slate-200 p-6 text-center space-y-3">
            <p class="text-sm text-slate-600">請從左側選擇角色，或點擊「新增角色」開始編輯。</p>
            <button
              class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 transition"
              @click="startCreate"
            >
              新增角色
            </button>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>
