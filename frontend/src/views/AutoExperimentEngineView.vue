<template>
  <div class="p-6 space-y-5">
    <section class="rounded-2xl bg-gradient-to-r from-slate-950 via-cyan-900 to-emerald-700 px-6 py-5 text-white shadow-lg">
      <div class="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        <div class="space-y-2">
          <p class="text-xs font-semibold uppercase tracking-[0.28em] text-cyan-200">P11-A3 Auto Experiment Engine</p>
          <h1 class="text-3xl font-bold">Auto Experiment Engine</h1>
          <p class="max-w-2xl text-sm text-slate-100/90">
            以既有 Prompt Control Panel、Prompt Studio、Context Inspector、Batch Jobs 與 LLM Settings 為基底，提供 bounded 的 prompt / context / parameter 實驗編排面。
          </p>
        </div>
        <div class="flex flex-wrap gap-2">
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/chapter-lab/prompt-control')">
            Prompt Controls
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/prompt-studio')">
            Prompt Studio
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/story/context-inspector')">
            Context Inspector
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/batch-jobs')">
            Batch Jobs
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/chapter-lab/ranking')">
            Ranking & Selection
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/settings')">
            Settings
          </button>
        </div>
      </div>
    </section>

    <div class="grid gap-4 xl:grid-cols-[1.1fr,0.9fr]">
      <section class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm space-y-4">
        <div>
          <h2 class="text-lg font-semibold text-slate-900">Experiment axes</h2>
          <p class="text-sm text-slate-600">
            每個軸只允許 bounded variants；真正的 prompt 家族與 evaluator 仍留在既有系統，不在這裡擴 scope。
          </p>
        </div>

        <div class="grid gap-4 lg:grid-cols-3">
          <div class="space-y-2">
            <p class="text-sm font-medium text-slate-700">Prompt variants</p>
            <label v-for="variant in promptVariants" :key="variant.id" class="flex items-center gap-3 rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700">
              <input v-model="variant.enabled" type="checkbox" class="rounded border-slate-300" />
              <span>{{ variant.label }}</span>
            </label>
          </div>

          <div class="space-y-2">
            <p class="text-sm font-medium text-slate-700">Context variants</p>
            <label v-for="variant in contextVariants" :key="variant.id" class="flex items-center gap-3 rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700">
              <input v-model="variant.enabled" type="checkbox" class="rounded border-slate-300" />
              <span>{{ variant.label }}</span>
            </label>
          </div>

          <div class="space-y-2">
            <p class="text-sm font-medium text-slate-700">Model params</p>
            <label v-for="variant in modelVariants" :key="variant.id" class="flex items-center gap-3 rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700">
              <input v-model="variant.enabled" type="checkbox" class="rounded border-slate-300" />
              <span>{{ variant.label }}</span>
            </label>
          </div>
        </div>
      </section>

      <section class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm space-y-4">
        <div>
          <h2 class="text-lg font-semibold text-slate-900">Bounded fanout</h2>
          <p class="text-sm text-slate-600">
            只允許小規模 batch；P11-A4 之前不做排名收斂，也不自動回寫。
          </p>
        </div>

        <div class="rounded-lg border border-dashed border-slate-300 bg-slate-50 px-4 py-3 text-sm text-slate-700">
          <p class="font-semibold text-slate-900">Experiment count</p>
          <p class="mt-2">{{ experimentCount }} runs across {{ activePromptCount }} prompt × {{ activeContextCount }} context × {{ activeModelCount }} model profiles</p>
          <p class="mt-1 text-xs text-slate-500">Hard preview cap: 6 runs shown below. Beyond that remains deferred until later ranking phases.</p>
        </div>

        <div class="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-700">
          <p class="font-semibold text-slate-900">Batch orchestration target</p>
          <p class="mt-2">Use existing Batch Jobs and Prompt Studio surfaces for execution, not a new scheduler.</p>
        </div>
      </section>
    </div>

    <section class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm space-y-4">
      <div class="flex items-center justify-between gap-4">
        <div>
          <h2 class="text-lg font-semibold text-slate-900">Preview runs</h2>
          <p class="text-sm text-slate-600">只做 deterministic preview，不做 evaluator selection 或 writeback。</p>
        </div>
        <span class="rounded-full bg-slate-900 px-3 py-1 text-xs font-semibold uppercase tracking-[0.24em] text-white">bounded preview</span>
      </div>

      <div class="grid gap-3 lg:grid-cols-2">
        <article v-for="run in previewRuns" :key="run.id" class="rounded-xl border border-slate-200 bg-slate-50 px-4 py-4 text-sm text-slate-700">
          <p class="font-semibold text-slate-900">{{ run.prompt }}</p>
          <p class="mt-2">Context: {{ run.context }}</p>
          <p class="mt-1">Model: {{ run.model }}</p>
        </article>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const promptVariants = reactive([
  { id: 'outline', label: 'Outline Draft', enabled: true },
  { id: 'scene', label: 'Scene Expansion', enabled: true },
  { id: 'hook', label: 'Commercial Hook', enabled: false },
])

const contextVariants = reactive([
  { id: 'worldbook', label: 'Worldbook heavy', enabled: true },
  { id: 'character', label: 'Character heavy', enabled: true },
  { id: 'rag', label: 'RAG boosted', enabled: false },
])

const modelVariants = reactive([
  { id: 'stable', label: 'Stable draft', enabled: true },
  { id: 'spicy', label: 'Higher temperature', enabled: true },
  { id: 'tight', label: 'Tighter max tokens', enabled: false },
])

const activePromptVariants = computed(() => promptVariants.filter(variant => variant.enabled))
const activeContextVariants = computed(() => contextVariants.filter(variant => variant.enabled))
const activeModelVariants = computed(() => modelVariants.filter(variant => variant.enabled))

const activePromptCount = computed(() => activePromptVariants.value.length)
const activeContextCount = computed(() => activeContextVariants.value.length)
const activeModelCount = computed(() => activeModelVariants.value.length)

const experimentCount = computed(() => activePromptCount.value * activeContextCount.value * activeModelCount.value)

const previewRuns = computed(() => {
  const runs: Array<{ id: string; prompt: string; context: string; model: string }> = []
  for (const prompt of activePromptVariants.value) {
    for (const context of activeContextVariants.value) {
      for (const model of activeModelVariants.value) {
        runs.push({
          id: `${prompt.id}-${context.id}-${model.id}`,
          prompt: prompt.label,
          context: context.label,
          model: model.label,
        })
      }
    }
  }
  return runs.slice(0, 6)
})

const goTo = (path: string) => {
  void router.push(path)
}
</script>
