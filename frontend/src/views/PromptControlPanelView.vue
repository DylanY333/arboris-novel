<template>
  <div class="p-6 space-y-5">
    <section class="rounded-2xl bg-gradient-to-r from-slate-900 via-teal-900 to-emerald-700 px-6 py-5 text-white shadow-lg">
      <div class="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        <div class="space-y-2">
          <p class="text-xs font-semibold uppercase tracking-[0.28em] text-emerald-200">P11-A2 Prompt / Context Control</p>
          <h1 class="text-3xl font-bold">Prompt Control Panel</h1>
          <p class="max-w-2xl text-sm text-slate-100/90">
            以既有 Prompt Studio、Context Inspector、Worldbook 與 LLM Settings surface 為基底，給 Chapter Lab 一個受限、可重播的控制面。
          </p>
        </div>
        <div class="flex flex-wrap gap-2">
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/chapter-lab')">
            Chapter Lab
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/prompt-studio')">
            Prompt Studio
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/story/context-inspector')">
            Context Inspector
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/worldbook')">
            Worldbook
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/settings')">
            Settings
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/chapter-lab/experiments')">
            Auto Experiments
          </button>
        </div>
      </div>
    </section>

    <div class="grid gap-4 lg:grid-cols-[1.15fr,0.85fr]">
      <section class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm space-y-4">
        <div>
          <h2 class="text-lg font-semibold text-slate-900">Prompt preset</h2>
          <p class="text-sm text-slate-600">
            只提供 bounded preset 與 notes；實際 prompt family 仍由 Prompt Studio 治理。
          </p>
        </div>

        <label class="block space-y-2">
          <span class="text-sm font-medium text-slate-700">Preset</span>
          <select v-model="promptState.preset" class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm">
            <option value="outline">Outline Draft</option>
            <option value="scene">Scene Expansion</option>
            <option value="hook">Commercial Hook</option>
          </select>
        </label>

        <label class="block space-y-2">
          <span class="text-sm font-medium text-slate-700">Prompt notes</span>
          <textarea
            v-model="promptState.notes"
            rows="5"
            class="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm"
            placeholder="記錄當前 prompt 意圖，但不直接改 canonical prompt family。"
          />
        </label>

        <div class="rounded-lg border border-dashed border-slate-300 bg-slate-50 px-4 py-3 text-sm text-slate-600">
          <p class="font-semibold text-slate-800">Current bounded intent</p>
          <p class="mt-2">Preset: {{ presetLabel }}</p>
          <p class="mt-1">Notes: {{ promptState.notes || '未填寫，將沿用 Chapter Lab 預設。' }}</p>
        </div>
      </section>

      <section class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm space-y-4">
        <div>
          <h2 class="text-lg font-semibold text-slate-900">Context bundle</h2>
          <p class="text-sm text-slate-600">
            僅切換現有 Worldbook / Character / RAG surfaces 的使用意圖，不生成新的 context subsystem。
          </p>
        </div>

        <label class="flex items-center gap-3 rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700">
          <input v-model="contextState.worldbook" type="checkbox" class="rounded border-slate-300" />
          Worldbook slices
        </label>
        <label class="flex items-center gap-3 rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700">
          <input v-model="contextState.characters" type="checkbox" class="rounded border-slate-300" />
          Character context
        </label>
        <label class="flex items-center gap-3 rounded-lg border border-slate-200 px-3 py-2 text-sm text-slate-700">
          <input v-model="contextState.rag" type="checkbox" class="rounded border-slate-300" />
          RAG snippets
        </label>

        <div class="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3 text-sm text-slate-600">
          <p class="font-semibold text-slate-800">Selected context</p>
          <p class="mt-2">{{ selectedContexts }}</p>
        </div>
      </section>
    </div>

    <section class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm space-y-4">
      <div>
        <h2 class="text-lg font-semibold text-slate-900">Model parameters</h2>
        <p class="text-sm text-slate-600">
          這裡只做 bounded preview；實際 provider / key / flow override 仍回到既有 LLM Settings surface。
        </p>
      </div>

      <div class="grid gap-4 lg:grid-cols-3">
        <label class="block space-y-2">
          <span class="text-sm font-medium text-slate-700">Temperature</span>
          <input v-model="modelState.temperature" type="range" min="0" max="1.2" step="0.1" class="w-full" />
          <span class="text-sm text-slate-600">{{ modelState.temperature.toFixed(1) }}</span>
        </label>

        <label class="block space-y-2">
          <span class="text-sm font-medium text-slate-700">Top P</span>
          <input v-model="modelState.topP" type="range" min="0.1" max="1" step="0.1" class="w-full" />
          <span class="text-sm text-slate-600">{{ modelState.topP.toFixed(1) }}</span>
        </label>

        <label class="block space-y-2">
          <span class="text-sm font-medium text-slate-700">Max tokens</span>
          <input v-model="modelState.maxTokens" type="range" min="800" max="3200" step="100" class="w-full" />
          <span class="text-sm text-slate-600">{{ modelState.maxTokens }}</span>
        </label>
      </div>

      <div class="rounded-lg border border-dashed border-slate-300 bg-slate-50 px-4 py-3 text-sm text-slate-600">
        <p class="font-semibold text-slate-800">Execution preview</p>
        <p class="mt-2">
          {{ presetLabel }} · {{ selectedContexts }} · temperature {{ modelState.temperature.toFixed(1) }} · top_p
          {{ modelState.topP.toFixed(1) }} · max_tokens {{ modelState.maxTokens }}
        </p>
      </div>

      <LLMSettings />
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive } from 'vue'
import { useRouter } from 'vue-router'

import LLMSettings from '@/components/LLMSettings.vue'

const router = useRouter()

const promptState = reactive({
  preset: 'outline',
  notes: '',
})

const contextState = reactive({
  worldbook: true,
  characters: true,
  rag: false,
})

const modelState = reactive({
  temperature: 0.7,
  topP: 0.9,
  maxTokens: 1800,
})

const presetLabels: Record<string, string> = {
  outline: 'Outline Draft',
  scene: 'Scene Expansion',
  hook: 'Commercial Hook',
}

const presetLabel = computed(() => presetLabels[promptState.preset] ?? promptState.preset)

const selectedContexts = computed(() => {
  const active: string[] = []
  if (contextState.worldbook) active.push('Worldbook')
  if (contextState.characters) active.push('Characters')
  if (contextState.rag) active.push('RAG')
  return active.length ? active.join(' / ') : 'No context surfaces selected'
})

const goTo = (path: string) => {
  void router.push(path)
}
</script>
