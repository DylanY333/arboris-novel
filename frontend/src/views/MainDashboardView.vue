<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { getDashboardSummary, type DashboardSummary } from '@/api/surfaceSummary'

const primaryEntries = [
  {
    routeName: 'InspirationMode',
    label: '灵感模式',
    description: '从一句话种子、灵感捕捉与故事开题开始。',
  },
  {
    routeName: 'StoryEngine',
    label: 'Story Engine',
    description: '整理蓝图、章节义务与故事推进节点。',
  },
  {
    routeName: 'PromptLibrary',
    label: 'Prompt Studio',
    description: '查找、审阅与迭代关键节点提示词模块。',
  },
  {
    routeName: 'WorldbookManager',
    label: '世界书融合',
    description: '管理世界规则、角色设定与融合后的世界书条目。',
  },
  {
    routeName: 'WritingDesk',
    label: '长篇工作区',
    description: '进入写作桌面，继续消费已批准的大纲、世界书与提示词。',
  },
]

const summary = ref<DashboardSummary | null>(null)
const loading = ref(false)
const loadError = ref('')

const statusCards = computed(() => {
  if (!summary.value) {
    return []
  }
  return [
    {
      label: 'LLM 配置',
      value: summary.value.llm_config_ready ? '已就绪' : '待设置',
      tone: summary.value.llm_config_ready ? 'emerald' : 'amber',
    },
    {
      label: '最近导入',
      value: summary.value.latest_imports[0]?.filename ?? '暂无记录',
      tone: 'slate',
    },
    {
      label: '批次队列',
      value: summary.value.active_batch_jobs.length > 0 ? `${summary.value.active_batch_jobs.length} 个进行中` : '当前空闲',
      tone: summary.value.active_batch_jobs.length > 0 ? 'indigo' : 'slate',
    },
    {
      label: 'RAG Debug v3',
      value: summary.value.rag_debug_v3_available ? '可用' : '不可用',
      tone: summary.value.rag_debug_v3_available ? 'emerald' : 'rose',
    },
  ]
})

const toneClass = (tone: string) => {
  switch (tone) {
    case 'emerald':
      return 'border-emerald-200 bg-emerald-50 text-emerald-700'
    case 'amber':
      return 'border-amber-200 bg-amber-50 text-amber-700'
    case 'indigo':
      return 'border-indigo-200 bg-indigo-50 text-indigo-700'
    case 'rose':
      return 'border-rose-200 bg-rose-50 text-rose-700'
    default:
      return 'border-slate-200 bg-slate-50 text-slate-700'
  }
}

const loadSummary = async () => {
  loading.value = true
  loadError.value = ''
  try {
    summary.value = await getDashboardSummary()
  } catch (error) {
    loadError.value = error instanceof Error ? error.message : '主控制台摘要加载失败'
  } finally {
    loading.value = false
  }
}

onMounted(() => {
  void loadSummary()
})
</script>

<template>
  <div class="min-h-screen bg-slate-100">
    <div class="mx-auto max-w-7xl px-6 py-10 space-y-8">
      <section class="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm space-y-6">
        <div class="flex flex-col gap-4 lg:flex-row lg:items-start lg:justify-between">
          <div class="space-y-3">
            <RouterLink
              :to="{ name: 'Home' }"
              class="inline-flex items-center gap-2 text-sm font-medium text-slate-500 transition hover:text-slate-800"
            >
              ← 返回创作中心
            </RouterLink>
            <div class="space-y-2">
              <p class="text-xs font-semibold uppercase tracking-[0.28em] text-slate-500">Arboris Novel</p>
              <h1 class="text-3xl font-bold tracking-tight text-slate-900">主控制台</h1>
              <p class="max-w-3xl text-sm leading-6 text-slate-600">
                这里承载主创作五入口，并将设定、导入/批次与 RAG Debug 统一收敛到次要操作区。
              </p>
            </div>
          </div>

          <div class="rounded-2xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-600 lg:w-[28rem]">
            <div class="flex items-center justify-between gap-3">
              <div>
                <p class="font-semibold text-slate-900">系统状态摘要</p>
                <p class="text-xs text-slate-500">由 /api/dashboard/summary 聚合提供。</p>
              </div>
              <button
                class="rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-600 transition hover:border-slate-300 hover:text-slate-900"
                @click="loadSummary"
              >
                刷新
              </button>
            </div>
            <p v-if="loading" class="mt-4 text-xs text-slate-500">正在读取系统摘要...</p>
            <p v-else-if="loadError" class="mt-4 text-xs text-rose-600">{{ loadError }}</p>
            <div v-else class="mt-4 grid gap-3 sm:grid-cols-2">
              <div
                v-for="card in statusCards"
                :key="card.label"
                :class="['rounded-2xl border px-4 py-3', toneClass(card.tone)]"
              >
                <p class="text-[11px] font-semibold uppercase tracking-wide opacity-80">{{ card.label }}</p>
                <p class="mt-2 text-sm font-semibold">{{ card.value }}</p>
              </div>
            </div>
          </div>
        </div>

        <div class="grid gap-4 md:grid-cols-2 xl:grid-cols-5">
          <RouterLink
            v-for="entry in primaryEntries"
            :key="entry.routeName"
            :to="{ name: entry.routeName }"
            class="group rounded-2xl border border-slate-200 bg-slate-900 p-5 text-left text-white transition hover:-translate-y-0.5 hover:border-slate-700 hover:shadow-lg"
          >
            <div class="space-y-3">
              <p class="text-sm font-semibold text-slate-100">{{ entry.label }}</p>
              <p class="text-xs leading-5 text-slate-300">{{ entry.description }}</p>
              <p class="text-xs font-medium text-slate-400 transition group-hover:text-slate-200">进入 →</p>
            </div>
          </RouterLink>
        </div>
      </section>

      <section class="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm space-y-5">
        <div class="space-y-1">
          <h2 class="text-lg font-semibold text-slate-900">次要操作区</h2>
          <p class="text-sm text-slate-600">
            将运营与除错能力降到第二层，不再与主创作入口混排。
          </p>
        </div>

        <div class="grid gap-4 md:grid-cols-3">
          <RouterLink
            :to="{ name: 'Settings' }"
            class="rounded-2xl border border-slate-200 bg-slate-50 p-5 transition hover:border-indigo-200 hover:bg-white hover:shadow-sm"
          >
            <div class="space-y-3">
              <p class="text-2xl">⚙️</p>
              <div>
                <p class="text-sm font-semibold text-slate-900">系统设置</p>
                <p class="mt-2 text-xs leading-5 text-slate-600">检查 LLM 配置、节点模型矩阵与系统级开关。</p>
              </div>
            </div>
          </RouterLink>

          <div class="rounded-2xl border border-slate-200 bg-slate-50 p-5">
            <div class="space-y-3">
              <p class="text-2xl">📥</p>
              <div>
                <p class="text-sm font-semibold text-slate-900">导入 / 批次</p>
                <p class="mt-2 text-xs leading-5 text-slate-600">同一入口卡内分流到小说导入与批次任务，不再单独占据主创作位。</p>
              </div>
              <div class="flex flex-wrap gap-3 pt-1">
                <RouterLink
                  :to="{ name: 'NovelImport' }"
                  class="inline-flex items-center rounded-xl bg-slate-900 px-3.5 py-2 text-xs font-semibold text-white transition hover:bg-slate-700"
                >
                  小说导入
                </RouterLink>
                <RouterLink
                  :to="{ name: 'BatchJobs' }"
                  class="inline-flex items-center rounded-xl border border-slate-300 px-3.5 py-2 text-xs font-semibold text-slate-700 transition hover:border-slate-400 hover:text-slate-900"
                >
                  批次任务
                </RouterLink>
              </div>
            </div>
          </div>

          <RouterLink
            :to="{ name: 'RAGDebugPanelV3' }"
            class="rounded-2xl border border-slate-200 bg-slate-50 p-5 transition hover:border-indigo-200 hover:bg-white hover:shadow-sm"
          >
            <div class="space-y-3">
              <p class="text-2xl">🧭</p>
              <div>
                <p class="text-sm font-semibold text-slate-900">RAG Debug v3</p>
                <p class="mt-2 text-xs leading-5 text-slate-600">检查检索、trace 与知识调用结果；旧 debug 入口统一收敛到这里。</p>
              </div>
            </div>
          </RouterLink>
        </div>
      </section>
    </div>
  </div>
</template>
