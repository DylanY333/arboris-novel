<template>
  <div class="max-w-6xl mx-auto p-6 space-y-6">
    <header class="flex items-center justify-between gap-3 flex-wrap">
      <div>
        <h1 class="text-2xl font-semibold text-slate-900">Dramatic Graph</h1>
        <p class="text-sm text-slate-500">查詢角色關係邊（情感/衝突/義務/權力/秘密/生存），可依類別與關鍵字篩選。</p>
      </div>
      <div class="flex gap-2">
        <input v-model="form.projectId" class="input w-44" placeholder="Project ID" />
        <input v-model="form.chapterId" class="input w-32" type="number" min="1" placeholder="章節 ID (可空)" />
        <button class="btn-primary" :disabled="disableLoad" @click="loadRelations">
          {{ store.loading ? '載入中…' : '載入' }}
        </button>
        <button class="btn-outline" :disabled="disableLoad" @click="loadTimeline">
          時間線
        </button>
        <button class="btn-outline" :disabled="!filteredRelations.length" @click="exportRelations">
          匯出 JSON
        </button>
      </div>
    </header>
    <p v-if="formError" class="text-sm text-rose-600">{{ formError }}</p>

    <section class="bg-white border border-slate-200 rounded-2xl shadow-sm p-4">
      <div class="flex items-center justify-between mb-3">
        <h2 class="text-lg font-semibold text-slate-800">關係列表</h2>
        <span class="text-xs text-slate-500">共 {{ relations.length }} 條</span>
      </div>
      <div class="flex flex-wrap gap-3 mb-3 text-sm">
        <label class="flex items-center gap-2">
          <span class="text-slate-600">類型</span>
          <select v-model="filters.relationType" class="input w-40">
            <option value="">全部</option>
            <option v-for="t in relationTypes" :key="t" :value="t">{{ t }}</option>
          </select>
        </label>
        <label class="flex items-center gap-2">
          <span class="text-slate-600">搜尋</span>
          <input v-model="filters.keyword" class="input w-48" placeholder="角色/摘要關鍵字" />
        </label>
        <button class="btn-outline" :disabled="disableLoad" @click="loadRelations">套用篩選</button>
      </div>
      <div v-if="store.error" class="text-rose-600 text-sm mb-3">{{ store.error }}</div>
      <div v-if="!relations.length" class="text-sm text-slate-500">目前沒有資料，請先執行抽取或填寫條件後載入。</div>
      <div v-else class="overflow-x-auto">
        <table class="min-w-full text-sm">
          <thead class="text-left text-slate-500 border-b">
            <tr>
              <th class="py-2 pr-4">來源</th>
              <th class="py-2 pr-4">目標</th>
              <th class="py-2 pr-4">類型</th>
              <th class="py-2 pr-4">強度</th>
              <th class="py-2 pr-4">摘要</th>
              <th class="py-2 pr-4">章節</th>
              <th class="py-2 pr-4">時間</th>
            </tr>
          </thead>
          <tbody class="divide-y">
            <tr v-for="edge in filteredRelations" :key="edge.id">
              <td class="py-2 pr-4 font-medium text-slate-800">{{ edge.source_name }}</td>
              <td class="py-2 pr-4 font-medium text-slate-800">{{ edge.target_name }}</td>
              <td class="py-2 pr-4">{{ edge.relation_type }}</td>
              <td class="py-2 pr-4">
                <div class="w-32 h-2 rounded-full bg-slate-200 overflow-hidden">
                  <div
                    class="h-full"
                    :class="edge.intensity >= 0 ? 'bg-emerald-500' : 'bg-rose-500'"
                    :style="{ width: `${Math.min(1, Math.abs(edge.intensity) / 10) * 100}%` }"
                  ></div>
                </div>
                <span class="text-xs text-slate-500">{{ edge.intensity }}</span>
              </td>
              <td class="py-2 pr-4 text-slate-600">{{ edge.summary || '—' }}</td>
              <td class="py-2 pr-4 text-slate-500">{{ edge.chapter_id ?? '—' }}</td>
              <td class="py-2 pr-4 text-xs text-slate-400">{{ new Date(edge.updated_at).toLocaleString() }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="bg-white border border-slate-200 rounded-2xl shadow-sm p-4">
      <div class="flex items-center justify-between mb-3">
        <h2 class="text-lg font-semibold text-slate-800">時間線（按章節順序）</h2>
        <span class="text-xs text-slate-500">共 {{ timelineRelations.length }} 條</span>
      </div>
      <div v-if="store.error" class="text-rose-600 text-sm mb-3">{{ store.error }}</div>
      <div v-if="!timelineRelations.length" class="text-sm text-slate-500">目前沒有時間線資料。</div>
      <div v-else class="space-y-2">
        <div
          v-for="edge in timelineRelations"
          :key="`tl-${edge.id}`"
          class="border border-slate-200 rounded-xl p-3 text-sm flex flex-wrap gap-2 items-center"
        >
          <span class="px-2 py-1 rounded-lg bg-slate-100 text-slate-600 text-xs">章節 {{ edge.chapter_id ?? '—' }}</span>
          <span class="font-semibold text-slate-800">{{ edge.source_name }}</span>
          <span class="text-slate-500">→</span>
          <span class="font-semibold text-slate-800">{{ edge.target_name }}</span>
          <span class="text-xs text-slate-500">{{ edge.relation_type }}</span>
          <span class="text-xs" :class="edge.intensity >= 0 ? 'text-emerald-600' : 'text-rose-600'">
            強度 {{ edge.intensity }}
          </span>
          <span class="text-slate-600 truncate">{{ edge.summary || '—' }}</span>
        </div>
      </div>
    </section>
    <section v-if="filteredRelations.length" class="bg-white border border-slate-200 rounded-2xl shadow-sm p-4">
      <header class="flex items-center justify-between mb-3">
        <div>
          <h2 class="text-lg font-semibold text-slate-800">力導向關係圖（簡易）</h2>
          <p class="text-xs text-slate-500">基於目前的篩選結果。</p>
        </div>
      </header>
      <ForceGraph :nodes="graphNodes" :links="graphLinks" :width="640" :height="360" />
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useDramaticGraphStore } from '@/stores/dramaticGraph'
import ForceGraph from '@/components/ForceGraph.vue'

const store = useDramaticGraphStore()
const route = useRoute()
const form = reactive({
  projectId: '',
  chapterId: '',
})
const filters = reactive({
  relationType: '',
  keyword: '',
})
const formError = ref<string | null>(null)

const disableLoad = computed(() => !form.projectId || store.loading)

const relations = computed(() => store.relations?.relations || [])
const timelineRelations = computed(() => store.timeline?.relations || [])
const relationTypes = computed(() => {
  const set = new Set(relations.value.map(r => r.relation_type).filter(Boolean))
  return Array.from(set)
})
const filteredRelations = computed(() => {
  return relations.value.filter(edge => {
    const typeOk = filters.relationType ? edge.relation_type === filters.relationType : true
    const keyword = filters.keyword.trim()
    const keywordOk = keyword
      ? [edge.source_name, edge.target_name, edge.summary || ''].some(text => text?.includes(keyword))
      : true
    return typeOk && keywordOk
  })
})

const graphNodes = computed(() => {
  const people = new Map<string, { id: string; label: string; color: string }>()
  filteredRelations.value.forEach(edge => {
    if (!people.has(edge.source_name)) {
      people.set(edge.source_name, { id: `n-${edge.source_name}`, label: edge.source_name, color: '#0ea5e9' })
    }
    if (!people.has(edge.target_name)) {
      people.set(edge.target_name, { id: `n-${edge.target_name}`, label: edge.target_name, color: '#a855f7' })
    }
  })
  return Array.from(people.values())
})

const graphLinks = computed(() => {
  return filteredRelations.value.map((edge, idx) => ({
    id: `l-${idx}`,
    source: `n-${edge.source_name}`,
    target: `n-${edge.target_name}`,
  }))
})

onMounted(() => {
  const projectId = (route.query.projectId as string) || ''
  if (projectId) {
    form.projectId = projectId
    loadRelations()
    loadTimeline()
  }
})

async function loadRelations() {
  if (!form.projectId) {
    formError.value = '請輸入 Project ID'
    return
  }
  formError.value = null
  const chapterId = form.chapterId ? Number(form.chapterId) : undefined
  await store.fetchRelations(form.projectId, chapterId)
}

async function loadTimeline() {
  if (!form.projectId) {
    formError.value = '請輸入 Project ID'
    return
  }
  formError.value = null
  await store.fetchTimeline(form.projectId)
}

function exportRelations() {
  const payload = {
    project_id: form.projectId,
    chapter_id: form.chapterId || null,
    relations: filteredRelations.value,
  }
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `relations_${form.projectId || 'export'}.json`
  a.click()
  URL.revokeObjectURL(url)
}
</script>
