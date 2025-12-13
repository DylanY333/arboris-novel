<template>
  <div class="max-w-6xl mx-auto p-6 space-y-6">
    <header class="flex items-center justify-between gap-3 flex-wrap">
      <div>
        <h1 class="text-2xl font-semibold text-slate-900">Plot Graph</h1>
        <p class="text-sm text-slate-500">查看事件因果圖、故事線映射與節點摘要。</p>
      </div>
      <div class="flex gap-2">
        <input v-model="form.projectId" class="input w-44" placeholder="Project ID" />
        <input v-model="form.chapterId" class="input w-32" type="number" min="1" placeholder="章節 ID (可空)" />
        <button class="btn-primary" :disabled="disableLoad" @click="loadGraph">
          {{ store.loading ? '載入中…' : '載入' }}
        </button>
        <button class="btn-outline" :disabled="!nodes.length && !edges.length && !storylines.length" @click="exportPlot">
          匯出 JSON
        </button>
      </div>
    </header>
    <p v-if="formError" class="text-sm text-rose-600">{{ formError }}</p>

    <section class="bg-white border border-slate-200 rounded-2xl shadow-sm p-4 space-y-4">
      <div class="flex items-center justify-between">
        <h2 class="text-lg font-semibold text-slate-800">節點</h2>
        <span class="text-xs text-slate-500">共 {{ nodes.length }} 個</span>
      </div>
      <div v-if="nodes.length" class="overflow-x-auto pb-3">
        <div class="flex items-center gap-4 min-w-[360px]">
          <div
            v-for="node in sortedNodes"
            :key="`lane-${node.id}`"
            class="flex flex-col items-center text-xs text-slate-600 min-w-[90px]"
          >
            <div class="w-3 h-3 rounded-full" :style="{ background: storylineColor(node.storyline) }"></div>
            <span class="font-semibold text-slate-800 mt-1">{{ node.sequence_label || node.time_marker || '—' }}</span>
            <span class="text-[11px] text-slate-500">{{ node.storyline || 'A' }}</span>
            <span class="text-[11px] text-slate-500 line-clamp-1 max-w-[80px] text-center">{{ node.title }}</span>
          </div>
        </div>
      </div>
      <div v-if="nodes.length" class="overflow-x-auto pb-3">
        <div class="flex items-center gap-3 min-w-[320px]">
          <div
            v-for="node in nodes"
            :key="`lane-${node.id}`"
            class="flex flex-col items-center text-xs text-slate-600 min-w-[80px]"
          >
            <div class="w-3 h-3 rounded-full" :style="{ background: storylineColor(node.storyline) }"></div>
            <span class="font-semibold text-slate-800 mt-1">{{ node.sequence_label || node.time_marker || '—' }}</span>
            <span class="text-[11px] text-slate-500">{{ node.storyline || 'A' }}</span>
          </div>
        </div>
      </div>
      <div v-if="store.error" class="text-rose-600 text-sm">{{ store.error }}</div>
      <div v-if="!nodes.length" class="text-sm text-slate-500">目前沒有節點，待抽取寫入後即可查看。</div>
      <div v-else class="grid gap-3 md:grid-cols-2">
        <article v-for="node in nodes" :key="node.id" class="border border-slate-200 rounded-xl p-3">
          <header class="flex items-start justify-between">
            <div>
              <p class="text-xs uppercase tracking-wide text-slate-500">
                <span :style="{ color: storylineColor(node.storyline) }">●</span>
                {{ node.sequence_label || '—' }} · {{ node.storyline || 'N/A' }}
              </p>
              <h3 class="text-base font-semibold text-slate-900">{{ node.title }}</h3>
            </div>
            <span class="text-xs text-slate-500">{{ node.node_type || 'event' }}</span>
          </header>
          <p class="text-sm text-slate-600 mt-2 line-clamp-3">{{ node.summary || '—' }}</p>
          <p class="text-xs text-slate-400 mt-1">章節：{{ node.chapter_id ?? '—' }} · 時標：{{ node.time_marker || '—' }}</p>
        </article>
      </div>
    </section>

    <section class="bg-white border border-slate-200 rounded-2xl shadow-sm p-4 space-y-3">
      <div class="flex items-center justify-between">
        <h2 class="text-lg font-semibold text-slate-800">因果邊</h2>
        <span class="text-xs text-slate-500">共 {{ edges.length }} 條</span>
      </div>
      <div v-if="!edges.length" class="text-sm text-slate-500">目前沒有邊。</div>
      <div v-else class="overflow-x-auto">
        <table class="min-w-full text-sm">
          <thead class="text-left text-slate-500 border-b">
            <tr>
              <th class="py-2 pr-4">來源</th>
              <th class="py-2 pr-4">指向</th>
              <th class="py-2 pr-4">關係</th>
              <th class="py-2 pr-4">權重</th>
              <th class="py-2 pr-4">備註</th>
            </tr>
          </thead>
          <tbody class="divide-y">
            <tr v-for="edge in edges" :key="edge.id">
              <td class="py-2 pr-4">{{ edge.src_id }}</td>
              <td class="py-2 pr-4">{{ edge.dst_id }}</td>
              <td class="py-2 pr-4">{{ edge.rel }}</td>
              <td class="py-2 pr-4">{{ edge.weight }}</td>
              <td class="py-2 pr-4 text-slate-500">{{ edge.note || '—' }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="bg-white border border-slate-200 rounded-2xl shadow-sm p-4 space-y-3">
      <div class="flex items-center justify-between">
        <h2 class="text-lg font-semibold text-slate-800">故事線映射</h2>
        <span class="text-xs text-slate-500">共 {{ storylines.length }} 條</span>
      </div>
      <div class="flex flex-wrap gap-3 text-sm">
        <label class="flex items-center gap-2">
          <span class="text-slate-600">過濾 Storyline</span>
          <select v-model="filters.storyline" class="input w-40">
            <option value="">全部</option>
            <option v-for="s in storylineOptions" :key="s" :value="s">{{ s }}</option>
          </select>
        </label>
        <button class="btn-outline" :disabled="disableLoad" @click="loadStorylines">
          重新載入故事線列表
        </button>
      </div>
      <div v-if="!storylines.length" class="text-sm text-slate-500">目前沒有故事線資料。</div>
      <ul v-else class="space-y-2 text-sm text-slate-700">
        <li v-for="line in filteredStorylines" :key="line.id" class="border border-slate-200 rounded-xl p-3">
          <div class="flex items-center justify-between">
            <span class="font-semibold">{{ line.storyline }}</span>
            <span class="text-xs text-slate-500">章節：{{ line.chapter_id ?? '—' }}</span>
          </div>
          <p class="text-slate-600 mt-1">{{ line.summary || '—' }}</p>
        </li>
      </ul>
    </section>

    <section v-if="nodes.length && edges.length" class="bg-white border border-slate-200 rounded-2xl shadow-sm p-4 space-y-3">
      <header class="flex items-center justify-between">
        <div>
          <h2 class="text-lg font-semibold text-slate-800">力導向劇情圖（簡易）</h2>
          <p class="text-xs text-slate-500">節點按故事線上色，邊為因果/關聯。</p>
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
  storyline: '',
})
const formError = ref<string | null>(null)

const disableLoad = computed(() => !form.projectId || store.loading)
const nodes = computed(() => store.plotGraph?.nodes || [])
const edges = computed(() => store.plotGraph?.edges || [])
const storylines = computed(() => store.plotGraph?.storylines || [])
const sortedNodes = computed(() => [...nodes.value].sort((a, b) => {
  const ta = a.sequence_label || a.time_marker || ''
  const tb = b.sequence_label || b.time_marker || ''
  return ta.localeCompare(tb, 'en', { numeric: true })
}))
const storylineOptions = computed(() => Array.from(new Set(storylines.value.map(s => s.storyline).filter(Boolean))))
const filteredStorylines = computed(() =>
  storylines.value.filter(line => (filters.storyline ? line.storyline === filters.storyline : true))
)
const storylineColor = (line?: string | null) => {
  if (!line) return '#64748b'
  const colors: Record<string, string> = { A: '#2563eb', B: '#0ea5e9', C: '#22c55e', Shadow: '#f97316' }
  return colors[line] || '#64748b'
}

async function loadGraph() {
  if (!form.projectId) {
    formError.value = '請輸入 Project ID'
    return
  }
  formError.value = null
  const chapterId = form.chapterId ? Number(form.chapterId) : undefined
  await store.fetchPlotGraph(form.projectId, chapterId)
}

async function loadStorylines() {
  if (!form.projectId) {
    formError.value = '請輸入 Project ID'
    return
  }
  formError.value = null
  await store.fetchStorylines(form.projectId)
}

function exportPlot() {
  const payload = {
    project_id: form.projectId,
    chapter_id: form.chapterId || null,
    nodes: nodes.value,
    edges: edges.value,
    storylines: storylines.value,
  }
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: 'application/json' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `plot_${form.projectId || 'export'}.json`
  a.click()
  URL.revokeObjectURL(url)
}

const graphNodes = computed(() =>
  nodes.value.map((n) => ({
    id: `n-${n.id}`,
    label: n.title,
    color: storylineColor(n.storyline),
  }))
)

const graphLinks = computed(() =>
  edges.value.map((e, idx) => ({
    id: `e-${idx}`,
    source: `n-${e.src_id}`,
    target: `n-${e.dst_id}`,
  }))
)

onMounted(() => {
  const projectId = (route.query.projectId as string) || ''
  if (projectId) {
    form.projectId = projectId
    loadGraph()
    loadStorylines()
  }
})
</script>
