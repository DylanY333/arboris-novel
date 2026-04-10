<template>
  <div class="min-h-screen bg-slate-50 p-6 sm:p-10">
    <div class="max-w-6xl mx-auto space-y-6">
      <header class="space-y-2">
        <h1 class="text-3xl font-bold text-slate-800">主控制台</h1>
        <p class="text-slate-500 text-sm">總覽最近小說、待處理 Inbox、Story Engine 入口等。</p>
      </header>

      <section class="grid gap-4 md:grid-cols-3">
        <router-link
          to="/settings"
          class="block rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:border-indigo-300 hover:shadow-md"
        >
          <p class="text-xs font-semibold uppercase tracking-wide text-indigo-500">系統設定</p>
          <h2 class="mt-2 text-xl font-semibold text-slate-900">節點模型矩陣</h2>
          <p class="mt-2 text-sm text-slate-500">檢查 LLM 配置與各流程節點專用模型設定。</p>
        </router-link>

        <router-link
          to="/import"
          class="block rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:border-indigo-300 hover:shadow-md"
        >
          <p class="text-xs font-semibold uppercase tracking-wide text-indigo-500">小說導入</p>
          <h2 class="mt-2 text-xl font-semibold text-slate-900">拆解與抽取設定</h2>
          <p class="mt-2 text-sm text-slate-500">上傳文本，檢查角色、世界觀與拆解選項是否可見。</p>
        </router-link>

        <router-link
          to="/batch-jobs"
          class="block rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:border-indigo-300 hover:shadow-md"
        >
          <p class="text-xs font-semibold uppercase tracking-wide text-indigo-500">批次任務</p>
          <h2 class="mt-2 text-xl font-semibold text-slate-900">批次佇列</h2>
          <p class="mt-2 text-sm text-slate-500">查看批次處理入口、進度與任務詳情。</p>
        </router-link>
      </section>
    </div>
  </div>
</template>
