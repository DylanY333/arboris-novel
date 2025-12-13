<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCharacterCitafStore } from '@/stores/characterCitaf'
import { useCharacterProfilesStore, type CharacterProfile } from '@/stores/characterProfiles'

const store = useCharacterCitafStore()
const profilesStore = useCharacterProfilesStore()
const route = useRoute()
const router = useRouter()
const characterName = ref('')
const linkedProfile = ref<CharacterProfile | null>(null)

const rawText = computed({
  get: () => store.sourceText,
  set: val => store.setSourceText(val),
})

const targetCharacterId = computed({
  get: () => store.targetCharacterId ?? '',
  set: val => store.setTargetCharacter(val || null),
})

const identityName = computed(() => {
  const identity = store.patchSuggestion?.patch.identity_core
  if (identity && typeof identity === 'object' && 'name' in identity) {
    const val = (identity as Record<string, unknown>).name
    return typeof val === 'string' ? val : JSON.stringify(val)
  }
  return ''
})

const prettyJson = (obj?: Record<string, unknown> | null) =>
  obj ? JSON.stringify(obj, null, 2) : ''

const psychologyJson = computed(() => prettyJson(store.patchSuggestion?.patch.psychology as Record<string, unknown> | null))
const voiceJson = computed(() => prettyJson(store.patchSuggestion?.patch.voice as Record<string, unknown> | null))
const tags = computed(() => store.patchSuggestion?.patch.tags ?? [])

const citafList = computed(() => {
  const drives = store.analysisResult?.drives
  const contradictions = store.analysisResult?.contradictions ?? []
  return [
    { key: 'contradictions', label: 'Contradictions', items: Array.isArray(contradictions) ? contradictions : [] },
    { key: 'instincts', label: 'Instincts', items: drives?.instincts ?? [] },
    { key: 'triggers', label: 'Triggers', items: drives?.triggers ?? [] },
    { key: 'aspirations', label: 'Aspirations', items: drives?.aspirations ?? [] },
    { key: 'fears', label: 'Fears', items: drives?.fears ?? [] },
  ].map(item => ({ ...item, count: item.items.length }))
})

const runAnalyze = async () => {
  if (!rawText.value.trim()) return
  await store.runCitafAnalysis({ characterName: characterName.value })
}

const onApplyPatch = async () => {
  await store.applyPatchToCurrentCharacter()
}

const goBackToCenter = () => {
  const id = store.lastApplyResult?.patchedProfile?.id || targetCharacterId.value
  if (id) {
    router.push({ name: 'CharacterCenter', query: { characterId: id } })
    return
  }
  router.push({ name: 'CharacterCenter' })
}

const loadProfile = async (id: string) => {
  if (!id || !id.trim()) {
    linkedProfile.value = null
    return
  }
  const profile = await profilesStore.fetchProfileById(id)
  linkedProfile.value = profile
}

watch(
  () => route.query.characterId,
  newId => {
    if (typeof newId === 'string' && newId.trim()) {
      if (targetCharacterId.value !== newId) {
        targetCharacterId.value = newId
      }
      void loadProfile(newId)
    }
  },
  { immediate: true }
)

const analysisTargetLabel = computed(() => {
  if (linkedProfile.value?.name) return linkedProfile.value.name
  if (linkedProfile.value?.id) return linkedProfile.value.id
  return targetCharacterId.value
})
</script>

<template>
  <div class="p-6 sm:p-10 bg-slate-50 min-h-screen">
    <div class="max-w-5xl mx-auto space-y-6">
      <header class="space-y-1">
        <p class="text-sm font-semibold text-indigo-600">Character · CITAF Analyzer</p>
        <h1 class="text-3xl font-bold text-slate-800">角色 CITAF 分析</h1>
        <p class="text-slate-500 text-sm">
          貼上角色描述或段落，快速抽取 CITAF 信號與可合併的角色補丁。
        </p>
        <p v-if="targetCharacterId" class="text-sm text-slate-700">
          正在為角色【{{ analysisTargetLabel || targetCharacterId }}】做 CITAF 分析
        </p>
        <p v-else class="text-sm text-slate-500">尚未指定角色 ID，可手動輸入後套用 patch。</p>
        <p
          v-if="targetCharacterId && !linkedProfile && !profilesStore.loadingOne"
          class="text-xs text-amber-600"
        >
          未找到角色資料，可手動修改角色 ID
        </p>
      </header>

      <section class="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 space-y-4">
        <div class="grid gap-4">
          <div class="space-y-1">
            <label class="text-sm font-medium text-slate-700">角色名稱（可選）</label>
            <input
              v-model="characterName"
              type="text"
              class="w-full rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              placeholder="例如：林安、船長、修道士"
            />
          </div>
          <div class="space-y-1">
            <label class="text-sm font-medium text-slate-700">角色相關文本（必填）</label>
            <textarea
              v-model="rawText"
              rows="6"
              class="w-full rounded-xl border border-slate-200 px-4 py-3 focus:outline-none focus:ring-2 focus:ring-indigo-500"
              placeholder="貼上角色介紹、段落或設定，包含恐懼、夢想、掙扎、觸發點等描述。"
            ></textarea>
          </div>
          <div class="flex items-center gap-3">
            <button
              class="px-5 py-2 rounded-lg bg-indigo-600 text-white font-semibold text-sm hover:bg-indigo-700 transition disabled:opacity-60 disabled:cursor-not-allowed"
              :disabled="store.isAnalyzing || !rawText.trim()"
              @click="runAnalyze"
            >
              {{ store.isAnalyzing ? '分析中…' : '分析角色' }}
            </button>
            <p v-if="store.isAnalyzing" class="text-sm text-slate-500">正在分析，請稍候…</p>
            <p v-if="store.error" class="text-sm text-rose-600">{{ store.error }}</p>
          </div>
        </div>
      </section>

      <section
        v-if="store.analysisResult"
        class="bg-white rounded-2xl border border-slate-200 shadow-sm p-6 space-y-6"
      >
        <div class="space-y-2">
          <h2 class="text-xl font-semibold text-slate-800">CITAF 信號</h2>
          <p class="text-sm text-slate-500">分析器抽取的五類信號，便於後續角色補全或一致性檢查。</p>
          <div class="grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
            <div v-for="signal in citafList" :key="signal.key" class="rounded-xl border border-slate-100 bg-slate-50 p-4 space-y-2">
              <div class="flex items-center justify-between">
                <p class="text-sm font-semibold text-slate-700">{{ signal.label }}</p>
                <span class="text-xs text-slate-400 uppercase">{{ signal.count }} items</span>
              </div>
              <ul class="space-y-1 text-sm text-slate-600">
                <li v-if="signal.items.length === 0" class="text-slate-400">無內容</li>
                <li v-for="(item, idx) in signal.items" :key="idx" class="flex items-start gap-2">
                  <span class="mt-0.5 h-2 w-2 rounded-full bg-indigo-400"></span>
                  <span>{{ item }}</span>
                </li>
              </ul>
            </div>
          </div>
        </div>

        <div class="space-y-3">
          <h2 class="text-xl font-semibold text-slate-800">角色補丁 (patch)</h2>
          <p class="text-sm text-slate-500">可合併至角色檔案的建議片段，含身份核心、心理、聲音與標籤。</p>

          <div class="rounded-xl border border-indigo-100 bg-indigo-50 p-4 space-y-3">
            <div class="grid sm:grid-cols-[2fr,1fr] gap-3 items-end">
              <div class="space-y-1">
                <label class="text-sm font-medium text-slate-700">目標角色 ID</label>
                <input
                  v-model="targetCharacterId"
                  type="text"
                  class="w-full rounded-xl border border-indigo-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
                  placeholder="請輸入要套用的角色 ID"
                />
              </div>
              <button
                class="w-full sm:w-auto px-5 py-2 rounded-lg bg-indigo-600 text-white font-semibold text-sm hover:bg-indigo-700 transition disabled:opacity-60 disabled:cursor-not-allowed"
                :disabled="!store.canApplyPatch"
                @click="onApplyPatch"
              >
                {{ store.isApplying ? '套用中…' : '套用到角色' }}
              </button>
            </div>
            <div class="text-sm">
              <p v-if="store.isApplying" class="text-slate-600">套用中…</p>
              <p v-else-if="store.lastApplyResult && !store.lastApplyResult.success" class="text-rose-600 font-semibold">
                {{ store.lastApplyResult?.message }}
              </p>
              <p
                v-else-if="store.lastApplyResult?.success && store.lastApplyResult?.patchedProfile"
                class="text-emerald-700 font-semibold"
              >
                已將 CITAF patch 套用到角色（ID: {{ store.lastApplyResult?.patchedProfile?.id }}）
              </p>
            </div>
            <div
              v-if="store.lastApplyResult?.success"
              class="flex items-center gap-3"
            >
              <button
                class="px-4 py-2 rounded-lg border border-slate-200 text-sm font-semibold text-slate-700 hover:bg-slate-50 transition"
                @click="goBackToCenter"
              >
                返回角色中心
              </button>
            </div>
          </div>

          <div class="grid md:grid-cols-2 gap-4">
            <div class="rounded-xl border border-slate-100 bg-slate-50 p-4 space-y-2">
              <p class="text-sm font-semibold text-slate-700">身份核心</p>
              <p class="text-sm text-slate-500">name: <span class="font-medium text-slate-800">{{ identityName || '—' }}</span></p>
            </div>
            <div class="rounded-xl border border-slate-100 bg-slate-50 p-4 space-y-2">
              <p class="text-sm font-semibold text-slate-700">心理 (psychology)</p>
              <pre v-if="psychologyJson" class="text-xs text-slate-700 bg-white border border-slate-200 rounded-lg p-3 overflow-x-auto whitespace-pre-wrap">{{ psychologyJson }}</pre>
              <p v-else class="text-sm text-slate-400">無內容</p>
            </div>
            <div class="rounded-xl border border-slate-100 bg-slate-50 p-4 space-y-2">
              <p class="text-sm font-semibold text-slate-700">聲音 (voice)</p>
              <pre v-if="voiceJson" class="text-xs text-slate-700 bg-white border border-slate-200 rounded-lg p-3 overflow-x-auto whitespace-pre-wrap">{{ voiceJson }}</pre>
              <p v-else class="text-sm text-slate-400">無內容</p>
            </div>
            <div class="rounded-xl border border-slate-100 bg-slate-50 p-4 space-y-2">
              <p class="text-sm font-semibold text-slate-700">標籤 (tags)</p>
              <div class="flex flex-wrap gap-2">
                <span v-if="!tags.length" class="text-sm text-slate-400">無標籤</span>
                <span
                  v-for="(tag, idx) in tags"
                  :key="idx"
                  class="px-3 py-1 rounded-full text-xs font-semibold bg-indigo-50 text-indigo-700 border border-indigo-100"
                >
                  {{ tag }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>
