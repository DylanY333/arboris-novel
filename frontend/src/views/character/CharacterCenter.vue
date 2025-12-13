<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import type {
  CITAFItem,
  CITAFSummary,
  CITAFv2,
  CharacterProfile,
  CharacterStorySignals,
} from '@/api/character'
import { useCharacterStore } from '@/stores/useCharacterStore'

type DraftCitafItem = CITAFItem & { examples: string[] }
type DraftCitaf = {
  contradictions: DraftCitafItem[]
  instincts: DraftCitafItem[]
  triggers: DraftCitafItem[]
  aspirations: DraftCitafItem[]
  fears: DraftCitafItem[]
  summary: CITAFSummary
}
type DraftProfile =
  Omit<CharacterProfile, 'id' | 'created_at' | 'updated_at' | 'citaf'> &
  Partial<Pick<CharacterProfile, 'id' | 'created_at' | 'updated_at'>> & {
    citaf: DraftCitaf
    story_signals: CharacterStorySignals
  }
type CitafDimension = 'contradictions' | 'instincts' | 'triggers' | 'aspirations' | 'fears'

const store = useCharacterStore()

const statusMessage = ref<string | null>(null)
const saving = ref(false)
const searchTerm = ref('')
const filterProject = ref('')
const filterNovel = ref('')
const selectedId = ref<string | null>(null)

const newStorySignals = (): CharacterStorySignals => ({
  is_protagonist: false,
  is_antagonist: false,
  is_love_interest: false,
  importance_level: undefined,
  pov_weight: undefined,
  screen_time_level: undefined,
})

const newCitaf = (): DraftCitaf => ({
  contradictions: [],
  instincts: [],
  triggers: [],
  aspirations: [],
  fears: [],
  summary: {} as CITAFSummary,
})

const cloneItems = (items: CITAFItem[]): DraftCitafItem[] =>
  items.map(item => ({
    ...item,
    examples: Array.isArray(item.examples) ? [...item.examples] : [],
    tags: item.tags ? [...item.tags] : undefined,
  }))

const cloneCitaf = (citaf: CITAFv2): DraftCitaf => ({
  contradictions: cloneItems(citaf.contradictions),
  instincts: cloneItems(citaf.instincts),
  triggers: cloneItems(citaf.triggers),
  aspirations: cloneItems(citaf.aspirations),
  fears: cloneItems(citaf.fears),
  summary: citaf.summary
    ? {
        ...citaf.summary,
        theme_links: citaf.summary.theme_links ? [...citaf.summary.theme_links] : undefined,
      }
    : ({} as CITAFSummary),
})

const createEmptyDraft = (): DraftProfile => ({
  id: undefined,
  created_at: undefined,
  updated_at: undefined,
  project_id: '',
  novel_id: '',
  name: '',
  zh_name: '',
  alias: '',
  gender: '',
  age: undefined,
  age_label: '',
  role: '',
  archetype: '',
  brief: '',
  biography: '',
  appearance: '',
  occupation: '',
  background: '',
  tags: [],
  citaf: newCitaf(),
  story_signals: newStorySignals(),
})

const hydrateDraft = (profile: CharacterProfile): DraftProfile => ({
  ...profile,
  tags: profile.tags ? [...profile.tags] : [],
  citaf: cloneCitaf(profile.citaf),
  story_signals: profile.story_signals ? { ...profile.story_signals } : newStorySignals(),
})

const draft = ref<DraftProfile>(createEmptyDraft())

const filteredCharacters = computed(() => {
  const keyword = searchTerm.value.trim().toLowerCase()
  const projectFilter = filterProject.value.trim().toLowerCase()
  const novelFilter = filterNovel.value.trim().toLowerCase()

  return store.characters.filter(item => {
    const matchKeyword =
      !keyword ||
      [item.name, item.role, item.archetype, ...(item.tags ?? [])].some(val =>
        (val ?? '').toLowerCase().includes(keyword),
      )
    const matchProject = !projectFilter || (item.project_id ?? '').toLowerCase().includes(projectFilter)
    const matchNovel = !novelFilter || (item.novel_id ?? '').toLowerCase().includes(novelFilter)
    return matchKeyword && matchProject && matchNovel
  })
})

const tagsInput = computed({
  get: () => (draft.value.tags ?? []).join(', '),
  set: value => {
    draft.value.tags = value
      .split(',')
      .map(token => token.trim())
      .filter(Boolean)
  },
})

const themeLinksInput = computed({
  get: () => (draft.value.citaf.summary?.theme_links ?? []).join(', '),
  set: value => {
    const themeLinks = value
      .split(',')
      .map(token => token.trim())
      .filter(Boolean)
    draft.value.citaf.summary = {
      ...draft.value.citaf.summary,
      theme_links: themeLinks.length ? themeLinks : undefined,
    }
  },
})

const selectCharacter = async (profile: CharacterProfile) => {
  const loaded = await store.loadCharacter(profile.id)
  const target = loaded ?? profile
  draft.value = hydrateDraft(target)
  selectedId.value = target.id
  statusMessage.value = null
}

const startCreate = () => {
  draft.value = createEmptyDraft()
  selectedId.value = null
  statusMessage.value = null
}

const addCitafItem = (dimension: CitafDimension) => {
  draft.value.citaf[dimension].push({
    label: '',
    description: '',
    strength: undefined,
    examples: [],
  })
}

const updateCitafItem = (dimension: CitafDimension, index: number, patch: Partial<CITAFItem>) => {
  const list = draft.value.citaf[dimension]
  if (!list[index]) return
  list[index] = { ...list[index], ...patch }
  list[index].examples = list[index].examples ?? []
}

const removeCitafItem = (dimension: CitafDimension, index: number) => {
  const list = draft.value.citaf[dimension]
  if (!list[index]) return
  list.splice(index, 1)
}

const saveCharacter = async () => {
  if (!draft.value.name.trim()) {
    statusMessage.value = '請輸入角色名稱'
    return
  }

  saving.value = true
  statusMessage.value = null
  const { id, created_at, updated_at, ...payload } = draft.value
  try {
    if (id) {
      const updated = await store.updateCharacter(id, payload)
      if (updated) {
        draft.value = hydrateDraft(updated)
        selectedId.value = updated.id
        statusMessage.value = '已更新角色'
      }
    } else {
      const created = await store.createCharacter(payload)
      if (created) {
        draft.value = hydrateDraft(created)
        selectedId.value = created.id
        statusMessage.value = '已建立角色'
      }
    }
  } finally {
    saving.value = false
  }
}

const deleteCharacter = async () => {
  if (!draft.value.id) return
  if (!confirm('確定要刪除此角色嗎？')) return
  const removed = await store.deleteCharacter(draft.value.id)
  if (removed) {
    startCreate()
    statusMessage.value = '已刪除角色'
    await store.loadCharacters()
  }
}

onMounted(() => {
  store.loadCharacters()
})
</script>

<template>
  <div class="min-h-screen bg-slate-50 p-6 sm:p-10">
    <div class="mx-auto max-w-7xl space-y-6">
      <header class="space-y-1">
        <p class="text-sm font-semibold text-emerald-600">Character · Profile v2</p>
        <h1 class="text-3xl font-bold text-slate-800">角色設定中心</h1>
        <p class="text-sm text-slate-500">
          管理角色基本資訊、故事定位，以及 CITAF v2 維度。左側快速瀏覽，右側即時編輯。
        </p>
      </header>

      <div class="grid items-start gap-4 lg:grid-cols-[1fr,1.5fr] lg:gap-6">
        <section class="space-y-4 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5">
          <div class="flex items-center justify-between gap-2">
            <div>
              <p class="text-sm font-semibold text-slate-800">角色列表</p>
              <p class="text-xs text-slate-500">共 {{ store.characters.length }} 位</p>
            </div>
            <div class="flex gap-2">
              <button
                class="rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700 transition hover:bg-slate-50"
                :disabled="store.isLoading"
                @click="store.loadCharacters()"
              >
                重新整理
              </button>
              <button
                class="rounded-lg bg-emerald-600 px-3 py-2 text-sm font-semibold text-white transition hover:bg-emerald-700"
                @click="startCreate"
              >
                新增角色
              </button>
            </div>
          </div>

          <div class="grid gap-2 sm:grid-cols-2">
            <input
              v-model="searchTerm"
              type="text"
              class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
              placeholder="搜尋名稱、角色定位或標籤…"
            />
            <div class="grid grid-cols-2 gap-2">
              <input
                v-model="filterProject"
                type="text"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                placeholder="Project"
              />
              <input
                v-model="filterNovel"
                type="text"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                placeholder="Novel"
              />
            </div>
          </div>

          <p v-if="store.error" class="text-sm text-rose-600">{{ store.error }}</p>
          <p v-if="store.isLoading" class="text-sm text-slate-500">載入角色中…</p>

          <div v-if="!store.isLoading">
            <p v-if="!filteredCharacters.length" class="text-sm text-slate-500">尚無角色，請先建立。</p>
            <ul v-else class="space-y-2">
              <li
                v-for="character in filteredCharacters"
                :key="character.id"
                class="cursor-pointer rounded-xl border border-slate-200 bg-white p-3 transition hover:border-emerald-400"
                :class="selectedId === character.id ? 'bg-emerald-50 border-emerald-400' : 'bg-white'"
                @click="selectCharacter(character)"
              >
                <div class="flex items-center justify-between gap-2">
                  <div>
                    <p class="text-sm font-semibold text-slate-800">{{ character.name }}</p>
                    <p class="text-xs text-slate-500">
                      {{ character.role || '未設定角色' }} · {{ character.archetype || '未設定原型' }}
                    </p>
                  </div>
                  <span class="text-xs text-slate-500">
                    {{
                      character.story_signals?.importance_level
                        ? `重要度 ${character.story_signals.importance_level}`
                        : ''
                    }}
                  </span>
                </div>
                <p class="mt-1 line-clamp-2 text-xs text-slate-500">
                  {{ character.brief || character.biography || '—' }}
                </p>
                <p class="mt-1 text-[11px] text-slate-400">
                  Tags: {{ character.tags?.join('、') || '—' }}
                </p>
              </li>
            </ul>
          </div>
        </section>

        <section class="space-y-5 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:p-6">
          <div class="flex items-center justify-between">
            <div>
              <p class="text-sm font-semibold text-slate-800">
                {{ draft.id ? '編輯角色' : '新角色' }}
              </p>
              <p class="text-xs text-slate-500">
                填寫基本資料與 CITAF，儲存後即可給 StoryEngine 使用。
              </p>
            </div>
            <div class="flex gap-2">
              <button
                class="rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700 transition hover:bg-slate-50"
                :disabled="saving"
                @click="startCreate"
              >
                清空
              </button>
              <button
                class="rounded-lg bg-emerald-600 px-3 py-2 text-sm font-semibold text-white transition hover:bg-emerald-700 disabled:opacity-60"
                :disabled="saving"
                @click="saveCharacter"
              >
                {{ saving ? '儲存中…' : '儲存角色' }}
              </button>
              <button
                v-if="draft.id"
                class="rounded-lg border border-rose-200 px-3 py-2 text-sm text-rose-600 transition hover:bg-rose-50"
                :disabled="saving"
                @click="deleteCharacter"
              >
                刪除
              </button>
            </div>
          </div>

          <p v-if="statusMessage" class="text-sm text-emerald-600">{{ statusMessage }}</p>

          <div class="grid gap-4 md:grid-cols-2">
            <div class="space-y-2">
              <label class="text-xs text-slate-500">名稱</label>
              <input
                v-model="draft.name"
                type="text"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                placeholder="角色名稱"
              />
            </div>
            <div class="space-y-2">
              <label class="text-xs text-slate-500">中文名</label>
              <input
                v-model="draft.zh_name"
                type="text"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                placeholder="例：蘇婉兒"
              />
            </div>
            <div class="space-y-2">
              <label class="text-xs text-slate-500">別名</label>
              <input
                v-model="draft.alias"
                type="text"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                placeholder="暱稱 / 化名"
              />
            </div>
            <div class="space-y-2">
              <label class="text-xs text-slate-500">性別</label>
              <input
                v-model="draft.gender"
                type="text"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                placeholder="男 / 女 / 其他"
              />
            </div>
            <div class="space-y-2">
              <label class="text-xs text-slate-500">年齡</label>
              <input
                v-model.number="draft.age"
                type="number"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
              />
            </div>
            <div class="space-y-2">
              <label class="text-xs text-slate-500">年齡標籤</label>
              <input
                v-model="draft.age_label"
                type="text"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                placeholder="少年 / 青年 / 中年"
              />
            </div>
            <div class="space-y-2">
              <label class="text-xs text-slate-500">角色定位</label>
              <input
                v-model="draft.role"
                type="text"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                placeholder="主角 / 反派 / 配角"
              />
            </div>
            <div class="space-y-2">
              <label class="text-xs text-slate-500">角色原型</label>
              <input
                v-model="draft.archetype"
                type="text"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                placeholder="Mentor / Trickster..."
              />
            </div>
          </div>

          <div class="grid gap-4 md:grid-cols-2">
            <div class="space-y-2">
              <label class="text-xs text-slate-500">Project ID</label>
              <input
                v-model="draft.project_id"
                type="text"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
              />
            </div>
            <div class="space-y-2">
              <label class="text-xs text-slate-500">Novel ID</label>
              <input
                v-model="draft.novel_id"
                type="text"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
              />
            </div>
          </div>

          <div class="space-y-2">
            <label class="text-xs text-slate-500">簡介</label>
            <textarea
              v-model="draft.brief"
              rows="2"
              class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
              placeholder="短描述 / logline"
            />
          </div>
          <div class="space-y-2">
            <label class="text-xs text-slate-500">背景 / 傳記</label>
            <textarea
              v-model="draft.biography"
              rows="3"
              class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
              placeholder="更詳細的背景敘述"
            />
          </div>

          <div class="grid gap-4 md:grid-cols-2">
            <div class="space-y-2">
              <label class="text-xs text-slate-500">外觀</label>
              <textarea
                v-model="draft.appearance"
                rows="2"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
              />
            </div>
            <div class="space-y-2">
              <label class="text-xs text-slate-500">職業 / 身份</label>
              <textarea
                v-model="draft.occupation"
                rows="2"
                class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
              />
            </div>
          </div>

          <div class="space-y-2">
            <label class="text-xs text-slate-500">Tags（以逗號分隔）</label>
            <input
              v-model="tagsInput"
              type="text"
              class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
            />
          </div>

          <div class="space-y-3 rounded-xl border border-slate-200 p-4">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm font-semibold text-slate-800">故事定位</p>
                <p class="text-xs text-slate-500">敘事中的重要性與視角權重</p>
              </div>
            </div>
            <div class="grid gap-3 md:grid-cols-3">
              <label class="inline-flex items-center gap-2 text-sm text-slate-700">
                <input v-model="draft.story_signals.is_protagonist" type="checkbox" class="rounded" />
                主角
              </label>
              <label class="inline-flex items-center gap-2 text-sm text-slate-700">
                <input v-model="draft.story_signals.is_antagonist" type="checkbox" class="rounded" />
                反派
              </label>
              <label class="inline-flex items-center gap-2 text-sm text-slate-700">
                <input v-model="draft.story_signals.is_love_interest" type="checkbox" class="rounded" />
                愛情線
              </label>
            </div>
            <div class="grid gap-3 md:grid-cols-3">
              <div class="space-y-1">
                <p class="text-xs text-slate-500">重要度（1-5）</p>
                <input
                  v-model.number="draft.story_signals.importance_level"
                  type="number"
                  min="1"
                  max="5"
                  class="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
              <div class="space-y-1">
                <p class="text-xs text-slate-500">POV 權重（0-10）</p>
                <input
                  v-model.number="draft.story_signals.pov_weight"
                  type="number"
                  min="0"
                  max="10"
                  class="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
              <div class="space-y-1">
                <p class="text-xs text-slate-500">出場層級</p>
                <input
                  v-model="draft.story_signals.screen_time_level"
                  type="text"
                  class="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                  placeholder="main / supporting / minor"
                />
              </div>
            </div>
          </div>

          <div class="space-y-3 rounded-xl border border-slate-200 p-4">
            <div class="flex items-center justify-between">
              <div>
                <p class="text-sm font-semibold text-slate-800">CITAF Summary</p>
                <p class="text-xs text-slate-500">核心衝突、致命缺陷、成長方向</p>
              </div>
            </div>
            <div class="grid gap-3 md:grid-cols-3">
              <div class="space-y-1">
                <p class="text-xs text-slate-500">Core Conflict</p>
                <textarea
                  v-model="draft.citaf.summary.core_conflict"
                  rows="2"
                  class="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
              <div class="space-y-1">
                <p class="text-xs text-slate-500">Fatal Flaw</p>
                <textarea
                  v-model="draft.citaf.summary.fatal_flaw"
                  rows="2"
                  class="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
              <div class="space-y-1">
                <p class="text-xs text-slate-500">Growth Arc Hint</p>
                <textarea
                  v-model="draft.citaf.summary.growth_arc_hint"
                  rows="2"
                  class="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
            </div>
            <div class="space-y-1">
              <p class="text-xs text-slate-500">Theme Links（以逗號分隔）</p>
              <input
                v-model="themeLinksInput"
                type="text"
                class="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
              />
            </div>
          </div>

          <div class="grid gap-4 md:grid-cols-2">
            <div
              v-for="dimension in ['contradictions', 'instincts', 'triggers', 'aspirations', 'fears']"
              :key="dimension"
              class="space-y-3 rounded-xl border border-slate-200 p-4"
            >
              <div class="flex items-center justify-between">
                <p class="text-sm font-semibold text-slate-800 capitalize">{{ dimension }}</p>
                <button
                  class="rounded-lg border border-slate-200 px-2 py-1 text-xs text-slate-700 transition hover:bg-slate-50"
                  type="button"
                  @click="addCitafItem(dimension as CitafDimension)"
                >
                  新增
                </button>
              </div>
              <div v-if="draft.citaf[dimension as CitafDimension].length" class="space-y-3">
                <div
                  v-for="(item, idx) in draft.citaf[dimension as CitafDimension]"
                  :key="idx"
                  class="space-y-2 rounded-lg border border-slate-100 p-3"
                >
                  <div class="flex gap-2">
                    <input
                      v-model="item.label"
                      type="text"
                      class="flex-1 rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                      placeholder="標題 / 特質"
                    />
                    <input
                      v-model.number="item.strength"
                      type="number"
                      min="1"
                      max="5"
                      class="w-20 rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                      placeholder="強度"
                    />
                  </div>
                  <textarea
                    v-model="item.description"
                    rows="2"
                    class="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                    placeholder="簡述 / 範例"
                  />
                  <div class="flex items-center justify-between gap-2">
                    <input
                      v-model="item.examples[0]"
                      type="text"
                      class="w-full rounded-lg border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-emerald-500"
                      placeholder="範例（可留空）"
                    />
                    <button
                      class="px-2 text-xs text-rose-600"
                      type="button"
                      @click="removeCitafItem(dimension as CitafDimension, idx)"
                    >
                      移除
                    </button>
                  </div>
                </div>
              </div>
              <p v-else class="text-xs text-slate-500">尚未新增項目</p>
            </div>
          </div>
        </section>
      </div>
    </div>
  </div>
</template>
