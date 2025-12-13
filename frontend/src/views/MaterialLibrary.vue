<template>
  <div class="p-6 lg:p-8 space-y-6">
    <header class="flex flex-wrap items-center gap-4 justify-between">
      <div>
        <h1 class="text-2xl font-semibold text-slate-900">素材庫</h1>
        <p class="text-sm text-slate-500">集中整理武器、術法、歷史、寫作技巧等資料，方便隨時引用。</p>
      </div>
      <div class="flex gap-2">
        <button
          class="px-4 py-2 rounded-lg text-sm border border-slate-200 text-slate-600 hover:bg-slate-100"
          @click="refreshMaterials"
        >
          重新整理
        </button>
        <button
          v-if="authStore.user?.is_admin"
          class="px-4 py-2 rounded-lg text-sm bg-indigo-600 text-white hover:bg-indigo-700"
          @click="openCreateModal"
        >
          新增素材
        </button>
      </div>
    </header>

    <div class="flex flex-wrap gap-4 items-center">
      <div class="flex-1 min-w-[220px]">
        <label class="text-xs text-slate-500 block mb-1">關鍵字搜尋</label>
        <input
          v-model="searchKeyword"
          type="text"
          placeholder="輸入名稱、摘要或來源"
          class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-indigo-100"
        />
      </div>
      <div class="w-full md:w-60">
        <label class="text-xs text-slate-500 block mb-1">分類</label>
        <select
          v-model.number="selectedCategoryId"
          class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-indigo-100"
        >
          <option :value="0">全部分類</option>
          <option
            v-for="option in categoryOptions"
            :key="option.id"
            :value="option.id"
          >
            {{ option.label }}
          </option>
        </select>
      </div>
      <div class="text-sm text-slate-500" v-if="materialStore.loadingMaterials">
        正在載入素材...
      </div>
      <div v-if="authStore.user?.is_admin" class="flex gap-2">
        <button
          class="px-4 py-2 rounded-lg border border-slate-200 text-sm text-slate-600 hover:bg-slate-50"
          @click="openCategoryModal"
        >
          新增分類
        </button>
      </div>
    </div>

    <div v-if="feedbackMessage" :class="['p-3 rounded-lg text-sm', feedbackType === 'error' ? 'bg-rose-50 text-rose-600 border border-rose-100' : 'bg-green-50 text-green-700 border border-green-100']">
      {{ feedbackMessage }}
    </div>

    <div class="grid lg:grid-cols-[1fr_360px] gap-6">
      <section class="space-y-3">
        <div
          v-for="material in materialStore.materials"
          :key="material.id"
          :class="[
            'border rounded-xl p-4 cursor-pointer transition hover:border-indigo-200',
            selectedMaterialId === material.id ? 'border-indigo-300 bg-indigo-50/50' : 'border-slate-200 bg-white'
          ]"
          @click="selectMaterial(material.id)"
        >
          <div class="flex justify-between items-start gap-3">
            <div>
              <p class="text-sm uppercase tracking-wide text-slate-400">{{ displayCategory(material.category_id) }}</p>
              <h3 class="text-lg font-semibold text-slate-900">{{ material.title }}</h3>
              <p v-if="material.subtitle" class="text-sm text-slate-500">{{ material.subtitle }}</p>
            </div>
            <span class="px-2 py-0.5 text-xs rounded-full border" :class="statusBadge(material.status)">
              {{ material.status }}
            </span>
          </div>
          <p class="text-sm text-slate-600 mt-2 line-clamp-2">
            {{ material.summary || material.content?.slice(0, 120) || '（尚未撰寫摘要）' }}
          </p>
          <div class="flex flex-wrap gap-2 mt-3">
            <span
              v-for="tag in material.tags || []"
              :key="`${material.id}-${tag}`"
              class="px-2 py-0.5 rounded-full text-xs bg-slate-100 text-slate-600"
            >
              {{ tag }}
            </span>
          </div>
          <p class="text-xs text-slate-400 mt-3">
            更新於 {{ formatDate(material.updated_at) }}
          </p>
        </div>
        <div
          v-if="!materialStore.loadingMaterials && !materialStore.materials.length"
          class="text-sm text-slate-500 text-center py-12 border border-dashed border-slate-200 rounded-2xl"
        >
          尚未有任何素材。{{ authStore.user?.is_admin ? '點擊「新增素材」開始收集資料。' : '請洽系統管理員建立素材。' }}
        </div>
      </section>

      <aside class="border border-slate-200 rounded-2xl bg-white p-4 lg:p-6 min-h-[420px]">
        <template v-if="activeMaterial">
          <div class="flex justify-between items-start gap-3">
            <div>
              <p class="text-xs uppercase tracking-wide text-slate-400">{{ displayCategory(activeMaterial.category_id) }}</p>
              <h2 class="text-xl font-semibold text-slate-900">{{ activeMaterial.title }}</h2>
              <p v-if="activeMaterial.source" class="text-xs text-slate-500 mt-1">來源：{{ activeMaterial.source }}</p>
            </div>
            <div class="flex gap-2">
              <button
                v-if="authStore.user?.is_admin"
                class="text-xs px-3 py-1 rounded-full border border-slate-200 text-slate-600 hover:bg-slate-50"
                @click.stop="togglePublish(activeMaterial)"
              >
                {{ activeMaterial.status === 'published' ? '轉為草稿' : '發布' }}
              </button>
              <button
                v-if="authStore.user?.is_admin"
                class="text-xs px-3 py-1 rounded-full border border-rose-200 text-rose-600 hover:bg-rose-50"
                @click.stop="handleDelete(activeMaterial)"
              >
                刪除
              </button>
            </div>
          </div>
          <p class="text-sm text-slate-600 mt-2" v-if="activeMaterial.summary">{{ activeMaterial.summary }}</p>
          <div class="mt-4 space-y-3 text-sm text-slate-700">
            <p v-if="activeMaterial.content" class="whitespace-pre-wrap leading-relaxed max-h-64 overflow-auto border border-slate-100 rounded-lg p-3 bg-slate-50">
              {{ activeMaterial.content }}
            </p>
            <div v-if="activeMaterial.extra_metadata" class="text-xs bg-slate-50 border border-slate-100 rounded-lg p-3">
              <p class="font-semibold text-slate-600 mb-1">結構化資訊</p>
              <pre class="whitespace-pre-wrap text-slate-600">{{ formatMetadata(activeMaterial.extra_metadata) }}</pre>
            </div>
            <div v-if="activeMaterial.attachments?.length" class="text-xs bg-slate-50 border border-slate-100 rounded-lg p-3 space-y-2">
              <p class="font-semibold text-slate-600">附件</p>
              <ul class="space-y-1">
                <li v-for="att in activeMaterial.attachments" :key="att.id" class="flex items-center justify-between gap-2">
                  <span class="text-slate-700">{{ att.filename }} ({{ (att.file_size / 1024).toFixed(1) }} KB)</span>
                  <a :href="attachmentLink(att)" class="text-indigo-600 hover:underline" download>下載</a>
                </li>
              </ul>
            </div>
          </div>
          <div class="mt-4">
            <p class="text-xs text-slate-400">建立：{{ formatDate(activeMaterial.created_at) }} · 更新：{{ formatDate(activeMaterial.updated_at) }}</p>
            <div class="flex flex-wrap gap-2 mt-3">
              <span
                v-for="tag in activeMaterial.tags || []"
                :key="`detail-${tag}`"
                class="px-2 py-0.5 rounded-full text-xs bg-amber-50 text-amber-700 border border-amber-100"
              >
                {{ tag }}
              </span>
            </div>
          </div>
        </template>
        <template v-else>
          <div class="h-full flex flex-col items-center justify-center text-center space-y-3 text-slate-500">
            <p class="text-lg font-semibold">尚未選擇素材</p>
            <p class="text-sm">從左側列表點擊一筆素材即可在此預覽詳細內容。</p>
          </div>
        </template>
      </aside>
    </div>

    <!-- Category Modal -->
    <div
      v-if="showCategoryModal"
      class="fixed inset-0 bg-slate-900/50 flex items-center justify-center z-50 p-4"
      @click.self="closeCategoryModal"
    >
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-lg">
        <header class="p-6 border-b border-slate-200">
          <h2 class="text-lg font-semibold text-slate-900">新增分類</h2>
          <p class="text-sm text-slate-500">可設定階層結構，方便快速篩選素材。</p>
        </header>
        <div class="p-6 space-y-4">
          <div>
            <label class="text-xs text-slate-500 block mb-1">分類名稱 *</label>
            <input
              v-model="categoryForm.name"
              type="text"
              class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-indigo-100"
            />
          </div>
          <div>
            <label class="text-xs text-slate-500 block mb-1">識別碼（Slug）</label>
            <input
              v-model="categoryForm.slug"
              type="text"
              class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-indigo-100"
              placeholder="未輸入則自動依名稱產生"
              @input="handleSlugInput"
            />
            <p class="text-[11px] text-slate-400 mt-1">僅限字母、數字與連字號，將用於 API 與 RAG 標記。</p>
          </div>
          <div class="grid md:grid-cols-2 gap-4">
            <div>
              <label class="text-xs text-slate-500 block mb-1">上層分類</label>
              <select
                v-model.number="categoryForm.parent_id"
                class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-indigo-100"
              >
                <option :value="0">（不設定）</option>
                <option
                  v-for="option in categoryOptions"
                  :key="`parent-${option.id}`"
                  :value="option.id"
                >
                  {{ option.label }}
                </option>
              </select>
            </div>
            <div>
              <label class="text-xs text-slate-500 block mb-1">排序</label>
              <input
                v-model.number="categoryForm.sort_order"
                type="number"
                min="0"
                class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-indigo-100"
              />
            </div>
          </div>
          <div>
            <label class="text-xs text-slate-500 block mb-1">描述</label>
            <textarea
              v-model="categoryForm.description"
              rows="3"
              class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-indigo-100"
            ></textarea>
          </div>
        </div>
        <footer class="p-6 border-t border-slate-200 flex justify-end gap-3">
          <button class="px-4 py-2 rounded-lg border border-slate-200 text-slate-600" @click="closeCategoryModal">取消</button>
          <button
            class="px-4 py-2 rounded-lg bg-indigo-600 text-white hover:bg-indigo-700 disabled:opacity-50"
            :disabled="!categoryForm.name.trim() || creatingCategory"
            @click="handleCreateCategory"
          >
            {{ creatingCategory ? '建立中…' : '建立分類' }}
          </button>
        </footer>
      </div>
    </div>

    <!-- Create Modal -->
    <div
      v-if="showCreateModal"
      class="fixed inset-0 bg-slate-900/50 flex items-center justify-center z-50 p-4"
      @click.self="closeCreateModal"
    >
      <div class="bg-white rounded-2xl shadow-2xl w-full max-w-2xl max-h-[90vh] overflow-y-auto">
        <header class="p-6 border-b border-slate-200">
          <h2 class="text-lg font-semibold text-slate-900">新增素材</h2>
          <p class="text-sm text-slate-500">可先以草稿形式儲存，稍後再補充內容或發布。</p>
        </header>
        <div class="p-6 space-y-4">
          <div class="flex gap-3 items-center">
            <label class="text-xs text-slate-500">建立方式</label>
            <div class="flex gap-2 text-sm">
              <label class="inline-flex items-center gap-1 cursor-pointer">
                <input type="radio" value="text" v-model="uploadMode" />
                直接編輯內容
              </label>
              <label class="inline-flex items-center gap-1 cursor-pointer">
                <input type="radio" value="file" v-model="uploadMode" />
                上傳檔案
              </label>
            </div>
          </div>
          <div>
            <label class="text-xs text-slate-500 block mb-1">標題 *</label>
            <input
              v-model="form.title"
              type="text"
              class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-indigo-100"
            />
          </div>
          <div class="grid md:grid-cols-2 gap-4">
            <div>
              <label class="text-xs text-slate-500 block mb-1">分類</label>
              <select
                v-model.number="form.category_id"
                class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-indigo-100"
              >
                <option :value="null">未指定</option>
                <option
                  v-for="option in categoryOptions"
                  :key="`modal-${option.id}`"
                  :value="option.id"
                >
                  {{ option.label }}
                </option>
              </select>
            </div>
            <div>
              <label class="text-xs text-slate-500 block mb-1">標籤（以逗號分隔）</label>
              <input
                v-model="form.tags"
                type="text"
                placeholder="例：武器, 玄幻"
                class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-indigo-100"
              />
            </div>
          </div>
          <div>
            <label class="text-xs text-slate-500 block mb-1">摘要</label>
            <textarea
              v-model="form.summary"
              rows="2"
              class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-indigo-100"
            ></textarea>
          </div>
          <div v-if="uploadMode === 'text'">
            <label class="text-xs text-slate-500 block mb-1">內容</label>
            <textarea
              v-model="form.content"
              rows="6"
              placeholder="可貼上段落、列表或條目。"
              class="w-full border border-slate-200 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring focus:ring-indigo-100"
            ></textarea>
          </div>
          <div v-else class="space-y-2">
            <label class="text-xs text-slate-500 block mb-1">上傳檔案</label>
            <input type="file" @change="onFileChange" class="w-full text-sm" />
            <p class="text-[11px] text-slate-400">支援 txt / md / docx / pdf，檔案將以附件形式保存。</p>
            <p v-if="uploadFileName" class="text-xs text-slate-500">已選擇：{{ uploadFileName }}</p>
          </div>
        </div>
        <footer class="p-6 border-t border-slate-200 flex justify-end gap-3">
          <button class="px-4 py-2 rounded-lg border border-slate-200 text-slate-600" @click="closeCreateModal">取消</button>
          <button
            class="px-4 py-2 rounded-lg bg-indigo-600 text-white hover:bg-indigo-700 disabled:opacity-50"
            :disabled="!form.title || creatingMaterial || (uploadMode === 'file' && !uploadFile)"
            @click="handleCreateMaterial"
          >
            {{ creatingMaterial ? '建立中…' : '儲存草稿' }}
          </button>
        </footer>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { useMaterialStore } from '@/stores/material'
import { useAuthStore } from '@/stores/auth'
import type { Material, MaterialCategory } from '@/api/material'

const materialStore = useMaterialStore()
const authStore = useAuthStore()

const searchKeyword = ref('')
const selectedCategoryId = ref<number | null>(0)
const selectedMaterialId = ref<number | null>(null)

const showCreateModal = ref(false)
const showCategoryModal = ref(false)
const creatingMaterial = ref(false)
const creatingCategory = ref(false)
const feedbackMessage = ref('')
const feedbackType = ref<'success' | 'error' | null>(null)
const searchDebounce = ref<number | null>(null)
const uploadMode = ref<'text' | 'file'>('text')
const uploadFile = ref<File | null>(null)
const uploadFileName = ref('')

const form = reactive({
  title: '',
  category_id: null as number | null,
  summary: '',
  content: '',
  tags: '',
})

const categoryForm = reactive({
  name: '',
  slug: '',
  parent_id: 0,
  sort_order: 0,
  description: '',
})
const categorySlugTouched = ref(false)

const categoryOptions = computed(() => {
  const groups = new Map<number | null, MaterialCategory[]>()
  materialStore.categories.forEach((category: MaterialCategory) => {
    const parent = category.parent_id ?? null
    if (!groups.has(parent)) groups.set(parent, [])
    groups.get(parent)!.push(category)
  })
  const result: { id: number; label: string }[] = []
  const traverse = (parentId: number | null, depth: number) => {
    const list = groups.get(parentId) ?? []
    list
      .sort((a, b) => a.sort_order - b.sort_order || a.id - b.id)
      .forEach((item) => {
        result.push({
          id: item.id,
          label: `${'— '.repeat(depth)}${item.name}`,
        })
        traverse(item.id, depth + 1)
      })
  }
  traverse(null, 0)
  return result
})

const slugifyValue = (value: string) => {
  const normalized = (value || '').trim().toLowerCase()
  if (!normalized) return ''
  return normalized
    .replace(/[^-\p{Letter}\p{Number}]+/gu, '-')
    .replace(/-+/g, '-')
    .replace(/^-|-$/g, '')
}

const activeMaterial = computed<Material | undefined>(() =>
  materialStore.materials.find((item: Material) => item.id === selectedMaterialId.value),
)

const statusBadge = (status: string) => {
  switch (status) {
    case 'published':
      return 'bg-green-50 text-green-700 border-green-100'
    case 'archived':
      return 'bg-rose-50 text-rose-600 border-rose-100'
    default:
      return 'bg-slate-50 text-slate-600 border-slate-200'
  }
}

const formatDate = (value: string) => {
  return new Date(value).toLocaleString()
}

const formatMetadata = (meta: Record<string, unknown>) => JSON.stringify(meta, null, 2)

const displayCategory = (categoryId?: number | null) => {
  if (!categoryId) return '未分類'
  const target = materialStore.categories.find((item: MaterialCategory) => item.id === categoryId)
  return target?.name || '未分類'
}

const attachmentLink = (att: { storage_path: string }) => {
  // 若 storage_path 是絕對路徑，可直接用 file:// 或後端提供靜態路徑；暫用原始路徑。
  return att.storage_path
}

const refreshMaterials = async () => {
  await materialStore.fetchMaterials({
    limit: 50,
    search: searchKeyword.value || undefined,
    category_ids: selectedCategoryId.value ? [selectedCategoryId.value] : undefined,
  })
  if (materialStore.materials.length && !selectedMaterialId.value) {
    selectedMaterialId.value = materialStore.materials[0].id
  } else if (selectedMaterialId.value) {
    const exists = materialStore.materials.some((item: Material) => item.id === selectedMaterialId.value)
    if (!exists && materialStore.materials.length) {
      selectedMaterialId.value = materialStore.materials[0].id
    }
  }
}

const selectMaterial = (id: number) => {
  selectedMaterialId.value = id
}

const openCreateModal = () => {
  form.title = ''
  form.category_id = selectedCategoryId.value && selectedCategoryId.value !== 0 ? selectedCategoryId.value : null
  form.summary = ''
  form.content = ''
  form.tags = ''
  uploadMode.value = 'text'
  uploadFile.value = null
  uploadFileName.value = ''
  showCreateModal.value = true
}

const closeCreateModal = () => {
  showCreateModal.value = false
}

const openCategoryModal = () => {
  categoryForm.name = ''
  categoryForm.slug = ''
  categoryForm.description = ''
  categoryForm.sort_order = 0
  categoryForm.parent_id = selectedCategoryId.value && selectedCategoryId.value !== 0 ? selectedCategoryId.value : 0
  categorySlugTouched.value = false
  showCategoryModal.value = true
}

const closeCategoryModal = () => {
  categorySlugTouched.value = false
  showCategoryModal.value = false
}

const parseTags = (raw: string) =>
  raw
    .split(/[,，、]/)
    .map((tag) => tag.trim())
    .filter(Boolean)

const handleCreateCategory = async () => {
  if (!categoryForm.name.trim()) return
  creatingCategory.value = true
  try {
    const payload = {
      name: categoryForm.name.trim(),
      slug: categoryForm.slug?.trim() || undefined,
      parent_id: categoryForm.parent_id && categoryForm.parent_id > 0 ? categoryForm.parent_id : null,
      description: categoryForm.description || null,
      sort_order: categoryForm.sort_order || 0,
    }
    const created = await materialStore.createCategory(payload)
    feedbackType.value = 'success'
    feedbackMessage.value = '分類已建立'
    selectedCategoryId.value = created.id
    showCategoryModal.value = false
    categorySlugTouched.value = false
    setTimeout(() => (feedbackMessage.value = ''), 3000)
  } catch (error) {
    feedbackType.value = 'error'
    feedbackMessage.value = error instanceof Error ? error.message : '建立分類失敗'
  } finally {
    creatingCategory.value = false
  }
}

const handleSlugInput = () => {
  categorySlugTouched.value = true
  categoryForm.slug = slugifyValue(categoryForm.slug)
}

const handleCreateMaterial = async () => {
  if (!form.title) return
  creatingMaterial.value = true
  try {
    let created
    if (uploadMode.value === 'file' && uploadFile.value) {
      const fd = new FormData()
      fd.append('file', uploadFile.value)
      fd.append('title', form.title)
      if (form.summary) fd.append('summary', form.summary)
      if (form.category_id) fd.append('category_id', String(form.category_id))
      if (form.tags) fd.append('tags', form.tags)
      created = await materialStore.uploadMaterial(fd)
    } else {
      const payload = {
        title: form.title,
        category_id: form.category_id,
        summary: form.summary || undefined,
        content: form.content || undefined,
        tags: form.tags ? parseTags(form.tags) : undefined,
        status: 'draft',
        is_public: false,
      }
      created = await materialStore.createMaterial(payload)
    }
    selectedMaterialId.value = created.id
    feedbackType.value = 'success'
    feedbackMessage.value = '素材已建立為草稿'
    setTimeout(() => (feedbackMessage.value = ''), 4000)
    closeCreateModal()
  } catch (error) {
    feedbackType.value = 'error'
    feedbackMessage.value = error instanceof Error ? error.message : '建立失敗'
  } finally {
    creatingMaterial.value = false
  }
}

const togglePublish = async (material: Material) => {
  try {
    const nextStatus = material.status === 'published'
    const updated = await materialStore.publishMaterial(material.id, !nextStatus)
    selectedMaterialId.value = updated.id
    feedbackType.value = 'success'
    feedbackMessage.value = nextStatus ? '已轉為草稿' : '素材已發布'
    setTimeout(() => (feedbackMessage.value = ''), 3000)
  } catch (error) {
    feedbackType.value = 'error'
    feedbackMessage.value = error instanceof Error ? error.message : '更新狀態失敗'
  }
}

const handleDelete = async (material: Material) => {
  if (!confirm(`確定要刪除「${material.title}」嗎？`)) return
  try {
    await materialStore.deleteMaterial(material.id)
    feedbackType.value = 'success'
    feedbackMessage.value = '素材已刪除'
    setTimeout(() => (feedbackMessage.value = ''), 3000)
    if (selectedMaterialId.value === material.id) {
      selectedMaterialId.value = materialStore.materials[0]?.id ?? null
    }
  } catch (error) {
    feedbackType.value = 'error'
    feedbackMessage.value = error instanceof Error ? error.message : '刪除失敗'
  }
}

onMounted(async () => {
  await materialStore.fetchCategories()
  await refreshMaterials()
})

watch(
  () => materialStore.materials.slice(),
  (list) => {
    if (!list.length) {
      selectedMaterialId.value = null
    } else if (!selectedMaterialId.value) {
      selectedMaterialId.value = list[0].id
    }
  },
)

watch(selectedCategoryId, async () => {
  await refreshMaterials()
})

watch(
  searchKeyword,
  (value) => {
    if (searchDebounce.value) {
      clearTimeout(searchDebounce.value)
    }
    searchDebounce.value = window.setTimeout(() => {
      refreshMaterials()
    }, value ? 400 : 0)
  },
)

watch(
  () => categoryForm.name,
  (value) => {
    if (!categorySlugTouched.value) {
      categoryForm.slug = slugifyValue(value)
    }
  },
)

const onFileChange = (event: Event) => {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  uploadFile.value = file || null
  uploadFileName.value = file?.name || ''
  if (file && !form.title) {
    form.title = file.name
  }
}
</script>
