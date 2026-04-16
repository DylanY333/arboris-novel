<template>
  <div class="min-h-screen flex items-center justify-center bg-slate-100 px-6">
    <div class="w-full max-w-md rounded-3xl border border-slate-200 bg-white p-8 text-center shadow-sm space-y-4">
      <p class="text-sm font-semibold uppercase tracking-[0.28em] text-slate-500">404</p>
      <h1 class="text-3xl font-bold text-slate-900">页面不存在</h1>
      <p class="text-sm leading-6 text-slate-600">找不到你要的页面。请返回创作中心，从 Home 重新进入需要的工作流。</p>
      <RouterLink
        :to="{ name: 'Home' }"
        class="inline-flex items-center rounded-xl bg-slate-900 px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-slate-700"
      >
        返回创作中心
      </RouterLink>
    </div>
  </div>
</template>
