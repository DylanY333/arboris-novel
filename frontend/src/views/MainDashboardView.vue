<script setup lang="ts">
const primaryEntries = [
  {
    routeName: 'InspirationCapture',
    label: '靈感模式',
    description: '從一句話種子、靈感捕捉與故事開題開始。',
    testId: 'primary-entry-inspiration',
  },
  {
    routeName: 'StoryEngine',
    label: '四層大綱',
    description: '進入故事引擎，整理藍圖、章節義務與推進節點。',
    testId: 'primary-entry-outline',
  },
  {
    routeName: 'PromptLibrary',
    label: 'Prompt Studio',
    description: '查找、提案、審核與回滾關鍵節點提示詞。',
    testId: 'primary-entry-prompt',
  },
  {
    routeName: 'WorldbookManager',
    label: '世界書融合',
    description: '管理世界規則、人物設定與融合後的世界書條目。',
    testId: 'primary-entry-worldbook',
  },
  {
    routeName: 'WritingDesk',
    label: '長篇工作區',
    description: '進入寫作桌面，消費已批准的大綱、世界書與提示詞。',
    testId: 'primary-entry-writingdesk',
  },
]

const secondaryEntries = [
  {
    routeName: 'Admin',
    label: '管理台',
    description: '管理系統開關、帳號與治理設定。',
    testId: 'secondary-entry-admin',
  },
  {
    routeName: 'RAGDebug',
    label: '除錯台',
    description: '檢查檢索、知識與上下文調用結果。',
    testId: 'secondary-entry-debug',
  },
  {
    routeName: 'StoryContextInspector',
    label: '追蹤面',
    description: '檢視故事上下文與章節消費情況。',
    testId: 'secondary-entry-trace',
  },
  {
    routeName: 'TokenDashboard',
    label: '診斷面',
    description: '確認 Token 使用與模型資源狀態。',
    testId: 'secondary-entry-diagnostic',
  },
]
</script>

<template>
  <div class="min-h-screen bg-slate-100">
    <div class="mx-auto max-w-7xl px-6 py-10 space-y-8">
      <section class="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm space-y-4">
        <div class="space-y-2">
          <p class="text-xs font-semibold uppercase tracking-[0.28em] text-slate-500">Novel System</p>
          <h1 class="text-3xl font-bold tracking-tight text-slate-900">主控制台</h1>
          <p class="max-w-3xl text-sm leading-6 text-slate-600">
            從這裡進入靈感、大綱、世界書、提示詞與長篇寫作主流程。所有真人操作驗證都必須從這裡起手。
          </p>
        </div>
        <div class="grid gap-3 md:grid-cols-2 xl:grid-cols-5">
          <RouterLink
            v-for="entry in primaryEntries"
            :key="entry.routeName"
            :to="{ name: entry.routeName }"
            :data-testid="entry.testId"
            class="group rounded-2xl border border-slate-200 bg-slate-50 p-5 text-left transition hover:border-slate-400 hover:bg-white hover:shadow-sm"
          >
            <div class="space-y-2">
              <p class="text-sm font-semibold text-slate-900">{{ entry.label }}</p>
              <p class="text-xs leading-5 text-slate-600">{{ entry.description }}</p>
              <p class="text-[11px] font-medium tracking-wide text-slate-500">Route · {{ entry.routeName }}</p>
            </div>
          </RouterLink>
        </div>
      </section>

      <section class="rounded-3xl border border-slate-200 bg-white p-8 shadow-sm space-y-4">
        <div class="space-y-1">
          <h2 class="text-lg font-semibold text-slate-900">治理 / 管理 / 除錯入口</h2>
          <p class="text-sm text-slate-600">
            這些入口不屬於一般創作主流程，但仍屬於使用者可達控制面，必須納入全按鍵驗證。
          </p>
        </div>
        <div class="grid gap-3 md:grid-cols-2 xl:grid-cols-4">
          <RouterLink
            v-for="entry in secondaryEntries"
            :key="entry.routeName"
            :to="{ name: entry.routeName }"
            :data-testid="entry.testId"
            class="rounded-2xl border border-dashed border-slate-300 bg-slate-50 p-5 text-left transition hover:border-slate-400 hover:bg-white"
          >
            <div class="space-y-2">
              <p class="text-sm font-semibold text-slate-900">{{ entry.label }}</p>
              <p class="text-xs leading-5 text-slate-600">{{ entry.description }}</p>
              <p class="text-[11px] font-medium tracking-wide text-slate-500">Route · {{ entry.routeName }}</p>
            </div>
          </RouterLink>
        </div>
      </section>
    </div>
  </div>
</template>
