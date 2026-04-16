<template>
  <div class="min-h-screen bg-slate-100">
    <div class="mx-auto max-w-6xl px-6 py-8 space-y-8">
      <header class="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        <div class="space-y-2">
          <p class="text-xs font-semibold uppercase tracking-[0.28em] text-slate-500">Arboris Novel</p>
          <h1 class="text-3xl font-bold text-slate-900">创作中心 Home</h1>
          <p class="max-w-3xl text-sm leading-6 text-slate-600">
            聚焦下一步：继续写作、进入主控制台、呼叫 Chat Assistant，其他工具收进 More Tools。
          </p>
        </div>
        <div class="flex flex-wrap items-center gap-3">
          <RouterLink
            :to="{ name: 'Settings' }"
            class="inline-flex items-center rounded-xl border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 transition hover:border-slate-400 hover:text-slate-900"
          >
            设置
          </RouterLink>
          <button
            class="inline-flex items-center rounded-xl border border-slate-300 px-4 py-2 text-sm font-medium text-slate-700 transition hover:border-slate-400 hover:text-slate-900"
            @click="handleLogout"
          >
            退出登录
          </button>
        </div>
      </header>

      <section class="grid gap-5 xl:grid-cols-[1.4fr,1fr]">
        <div class="rounded-3xl border border-slate-200 bg-white p-7 shadow-sm space-y-5">
          <div class="space-y-3">
            <p class="text-sm font-semibold text-indigo-600">继续创作 / 最近工作</p>
            <h2 class="text-2xl font-semibold text-slate-900">
              {{ resumeTarget?.label ?? '准备开始下一段创作' }}
            </h2>
            <p class="text-sm leading-6 text-slate-600">
              {{
                resumeTarget
                  ? '最近的 Writing Desk 快照已经整理成可恢复目标，点击即可带着项目上下文继续。'
                  : '还没有可恢复的 Writing Desk 目标。你可以先去灵感模式开始一个新项目，或进入工作台查看现有工程。'
              }}
            </p>
          </div>

          <div class="flex flex-wrap gap-3">
            <button
              class="inline-flex items-center rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-slate-700"
              @click="goToResume"
            >
              {{ resumeTarget ? '继续工作' : '开始创作' }}
            </button>
            <RouterLink
              :to="{ name: 'Dashboard' }"
              class="inline-flex items-center rounded-xl border border-slate-300 px-4 py-2.5 text-sm font-semibold text-slate-700 transition hover:border-slate-400 hover:text-slate-900"
            >
              进入主控制台
            </RouterLink>
          </div>

          <div v-if="summaryLoading" class="rounded-2xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-500">
            正在读取首页摘要...
          </div>
          <div v-else-if="summaryError" class="rounded-2xl border border-rose-200 bg-rose-50 p-4 text-sm text-rose-700">
            {{ summaryError }}
          </div>
          <div v-else class="grid gap-4 lg:grid-cols-2">
            <div class="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div class="flex items-center justify-between gap-3">
                <div>
                  <p class="text-sm font-semibold text-slate-900">最近项目</p>
                  <p class="text-xs text-slate-500">从最近工作回到项目细节。</p>
                </div>
                <RouterLink :to="{ name: 'NovelWorkspace' }" class="text-xs font-medium text-indigo-600 hover:text-indigo-700">
                  查看全部 →
                </RouterLink>
              </div>
              <ul class="mt-4 space-y-3">
                <li v-if="recentProjects.length === 0" class="text-sm text-slate-500">还没有项目记录。</li>
                <li v-for="project in recentProjects" :key="project.id">
                  <button
                    class="flex w-full items-center justify-between rounded-xl border border-slate-200 bg-white px-3 py-3 text-left transition hover:border-slate-300 hover:shadow-sm"
                    @click="openProject(project.id)"
                  >
                    <div>
                      <p class="text-sm font-medium text-slate-900">{{ project.title }}</p>
                      <p class="mt-1 text-xs text-slate-500">{{ project.status || 'draft' }} · {{ formatDate(project.updated_at) }}</p>
                    </div>
                    <span class="text-xs font-medium text-slate-400">进入 →</span>
                  </button>
                </li>
              </ul>
            </div>

            <div class="rounded-2xl border border-slate-200 bg-slate-50 p-4">
              <div>
                <p class="text-sm font-semibold text-slate-900">最近快照</p>
                <p class="text-xs text-slate-500">供 Home 继续工作卡选择恢复目标。</p>
              </div>
              <ul class="mt-4 space-y-3">
                <li v-if="recentSnapshots.length === 0" class="text-sm text-slate-500">暂无可恢复快照。</li>
                <li
                  v-for="snapshot in recentSnapshots"
                  :key="snapshot.snapshot_id"
                  class="rounded-xl border border-slate-200 bg-white px-3 py-3"
                >
                  <p class="text-sm font-medium text-slate-900">{{ snapshot.project_id ?? '未绑定项目' }}</p>
                  <p class="mt-1 text-xs text-slate-500">
                    {{ formatDate(snapshot.created_at) }} · {{ snapshot.route_hint ?? '/writing-desk' }}
                  </p>
                </li>
              </ul>
            </div>
          </div>
        </div>

        <div class="rounded-3xl border border-slate-200 bg-white p-7 shadow-sm space-y-5">
          <div class="space-y-2">
            <p class="text-sm font-semibold text-indigo-600">Chat Assistant 快速指令</p>
            <h2 class="text-xl font-semibold text-slate-900">不离开首页也能先下指令</h2>
            <p class="text-sm leading-6 text-slate-600">
              Quick actions 维持前端配置，不塞进 backend summary；你可以直接带着意图进入 Chat Assistant。
            </p>
          </div>

          <div class="flex flex-wrap gap-2">
            <button
              v-for="useCase in assistantUseCases"
              :key="useCase.label"
              class="rounded-full bg-slate-100 px-3 py-1.5 text-xs font-medium text-slate-600 transition hover:bg-slate-200"
              @click="openChatAssistantTip(useCase.message)"
            >
              {{ useCase.label }}
            </button>
          </div>

          <RouterLink
            :to="{ name: 'ChatAssistant' }"
            class="inline-flex items-center rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-indigo-700"
          >
            打开 Chat Assistant
          </RouterLink>

          <div class="rounded-2xl border border-slate-200 bg-slate-50 p-4">
            <div class="flex items-center justify-between gap-3">
              <div>
                <p class="text-sm font-semibold text-slate-900">最近更新</p>
                <p class="text-xs text-slate-500">只保留摘要，不再让首页承载满版导航。</p>
              </div>
              <button
                class="text-xs font-medium text-slate-500 hover:text-slate-800"
                @click="loadSummary"
              >
                刷新
              </button>
            </div>
            <ul class="mt-4 space-y-3">
              <li v-if="updateLogs.length === 0" class="text-sm text-slate-500">暂无更新日志。</li>
              <li v-for="log in updateLogs" :key="log.id" class="rounded-xl border border-slate-200 bg-white px-3 py-3">
                <p class="text-sm text-slate-700">{{ log.content }}</p>
                <p class="mt-1 text-xs text-slate-400">{{ formatDate(log.created_at) }}</p>
              </li>
            </ul>
          </div>
        </div>
      </section>

      <section class="rounded-3xl border border-slate-200 bg-white p-7 shadow-sm space-y-4">
        <div class="flex items-center justify-between gap-3">
          <div>
            <p class="text-sm font-semibold text-slate-900">More Tools</p>
            <p class="text-xs text-slate-500">保留 secondary tools，但不再抢占 Home 首屏主导权。</p>
          </div>
          <button
            class="rounded-xl border border-slate-300 px-3 py-2 text-xs font-semibold text-slate-700 transition hover:border-slate-400 hover:text-slate-900"
            @click="showMoreTools = !showMoreTools"
          >
            {{ showMoreTools ? '收起' : '展开' }}
          </button>
        </div>

        <div v-if="showMoreTools" class="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          <div v-for="group in moreToolGroups" :key="group.title" class="rounded-2xl border border-slate-200 bg-slate-50 p-4">
            <p class="text-sm font-semibold text-slate-900">{{ group.title }}</p>
            <p class="mt-1 text-xs text-slate-500">{{ group.description }}</p>
            <div class="mt-4 flex flex-wrap gap-2">
              <RouterLink
                v-for="tool in group.items"
                :key="tool.routeName"
                :to="{ name: tool.routeName }"
                class="inline-flex items-center rounded-full border border-slate-300 bg-white px-3 py-1.5 text-xs font-medium text-slate-600 transition hover:border-slate-400 hover:text-slate-900"
              >
                {{ tool.label }}
              </RouterLink>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import type { HomeSummary, UpdateLogSummary } from '@/api/surfaceSummary'
import { getHomeSummary } from '@/api/surfaceSummary'

const router = useRouter()
const authStore = useAuthStore()
const summary = ref<HomeSummary | null>(null)
const summaryLoading = ref(false)
const summaryError = ref('')
const showMoreTools = ref(false)

const assistantUseCases = [
  { label: '查 Token 成本', message: '查詢專案 token 成本' },
  { label: '看评估摘要', message: '列出最近的評估摘要' },
  { label: '生成资源计划', message: '為目前章節生成資源計畫' },
  { label: '追批次状态', message: '查看批次任務進度' },
]

const resumeTarget = computed(() => summary.value?.resume_target ?? null)
const recentProjects = computed(() => summary.value?.recent_projects ?? [])
const recentSnapshots = computed(() => summary.value?.recent_snapshots ?? [])
const updateLogs = computed<UpdateLogSummary[]>(() => summary.value?.update_logs ?? [])
const surfaceFlags = computed(() => summary.value?.surface_flags)

const moreToolGroups = computed(() => {
  const flags = surfaceFlags.value
  return [
    {
      title: '项目与资源',
      description: '回到项目总览、资源规划与角色中心。',
      items: [
        { label: 'Novel Workspace', routeName: 'NovelWorkspace', enabled: flags?.novel_workspace ?? true },
        { label: 'Resource Planner', routeName: 'ResourcePlanner', enabled: flags?.resource_planner ?? true },
        { label: 'Character Center', routeName: 'CharacterCenter', enabled: flags?.character_center ?? true },
        { label: '素材库', routeName: 'MaterialLibrary', enabled: flags?.material_library ?? true },
      ],
    },
    {
      title: '运营与观察',
      description: 'Token、Council 与高光/图谱观察面。',
      items: [
        { label: 'Token Dashboard', routeName: 'TokenDashboard', enabled: flags?.token_dashboard ?? true },
        { label: 'Model Council', routeName: 'ModelCouncil', enabled: flags?.model_council ?? true },
        { label: 'Highlights', routeName: 'HighlightLibrary', enabled: flags?.highlight_library ?? true },
      ],
    },
    {
      title: '结构辅助',
      description: '查看关系、剧情与资源库等 secondary surfaces。',
      items: [
        { label: '人物关系', routeName: 'RelationshipGraph', enabled: flags?.story_graph_tools ?? true },
        { label: 'Plot Graph', routeName: 'PlotGraph', enabled: flags?.story_graph_tools ?? true },
        { label: '资源库', routeName: 'ResourceLibrary', enabled: true },
      ],
    },
  ].map((group) => ({
    ...group,
    items: group.items.filter((item) => item.enabled),
  }))
})

const formatDate = (value?: string | null) => {
  if (!value) return '—'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return value
  return new Intl.DateTimeFormat('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
  }).format(date)
}

const loadSummary = async () => {
  summaryLoading.value = true
  summaryError.value = ''
  try {
    summary.value = await getHomeSummary()
  } catch (error) {
    summaryError.value = error instanceof Error ? error.message : '首页摘要加载失败'
  } finally {
    summaryLoading.value = false
  }
}

const goToResume = async () => {
  const target = resumeTarget.value
  if (!target) {
    await router.push({ name: 'InspirationMode' })
    return
  }
  const query: Record<string, string> = {}
  if (target.project_id) {
    query.project_id = target.project_id
  }
  if (target.chapter_id !== undefined && target.chapter_id !== null) {
    query.chapter_id = String(target.chapter_id)
  }
  await router.push({ path: target.path || '/writing-desk', query })
}

const openProject = async (projectId: string) => {
  await router.push({ name: 'NovelDetail', params: { id: projectId } })
}

const openChatAssistantTip = async (message?: string) => {
  await router.push({
    name: 'ChatAssistant',
    query: message ? { message } : undefined,
  })
}

const handleLogout = async () => {
  authStore.logout()
  await router.push('/login')
}

onMounted(() => {
  void loadSummary()
})
</script>
