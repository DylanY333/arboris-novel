<template>
  <div class="space-y-5 p-6">
    <section class="rounded-2xl bg-gradient-to-r from-slate-950 via-emerald-900 to-cyan-700 px-6 py-5 text-white shadow-lg">
      <div class="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        <div class="space-y-2">
          <p class="text-xs font-semibold uppercase tracking-[0.28em] text-emerald-200">P11-A5 Feedback Loop Integration</p>
          <h1 class="text-3xl font-bold">Feedback Loop Integration</h1>
          <p class="max-w-2xl text-sm text-slate-100/90">
            將 ranking winner 以 bounded writeback 的方式回送到既有 WritingDesk、Prompt Controls 與 Prompt Library surfaces。
            不新增 subsystem、不新增 backend write path，也不越界到 P12。
          </p>
        </div>
        <div class="flex flex-wrap gap-2">
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/chapter-lab/ranking')">
            Ranking
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/writing-desk')">
            WritingDesk
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/chapter-lab/prompt-control')">
            Prompt Controls
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/prompt-library')">
            Prompt Library
          </button>
        </div>
      </div>
    </section>

    <div class="grid gap-4 xl:grid-cols-[1.2fr,0.8fr]">
      <section class="space-y-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <div>
          <h2 class="text-lg font-semibold text-slate-900">Bounded writeback targets</h2>
          <p class="text-sm text-slate-600">
            Selected winner stays deterministic. A5 only maps that winner into existing surfaces and records what should be updated next.
          </p>
        </div>

        <div class="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          <article
            v-for="target in writebackTargets"
            :key="target.id"
            class="rounded-xl border border-slate-200 bg-slate-50 px-4 py-4 text-sm text-slate-700"
          >
            <div class="flex items-center justify-between">
              <p class="font-semibold text-slate-900">{{ target.label }}</p>
              <span class="rounded-full bg-slate-900 px-2 py-1 text-[11px] font-semibold uppercase tracking-[0.2em] text-white">
                {{ target.mode }}
              </span>
            </div>
            <p class="mt-3 text-sm text-slate-700">{{ target.summary }}</p>
            <p class="mt-3 text-xs text-slate-500">{{ target.boundary }}</p>
          </article>
        </div>
      </section>

      <section class="space-y-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <div>
          <h2 class="text-lg font-semibold text-slate-900">Deterministic replay contract</h2>
          <p class="text-sm text-slate-600">
            Replay remains bounded to sealed ranking output and existing UI surfaces only.
          </p>
        </div>

        <div class="rounded-xl border border-dashed border-slate-300 bg-slate-50 px-4 py-4">
          <p class="text-xs font-semibold uppercase tracking-[0.24em] text-slate-500">Selected winner</p>
          <p class="mt-2 text-xl font-bold text-slate-900">{{ selectedWinner.label }}</p>
          <p class="mt-2 text-sm text-slate-700">
            Composite {{ selectedWinner.total }} stays unchanged from P11-A4 and is replayed into bounded writeback targets only.
          </p>
          <p class="mt-3 text-xs text-slate-500">
            No new subsystem. No new backend write path. No mirror writes. No expansion beyond P11-A5-QA.
          </p>
        </div>

        <div class="rounded-xl border border-slate-200 bg-slate-50 px-4 py-4 text-sm text-slate-700">
          <p class="font-semibold text-slate-900">Terminal boundary</p>
          <p class="mt-2">
            P11 terminates at P11-A5-QA. This page does bounded writeback integration only and forbids automatic expansion to any later phase.
          </p>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()

const selectedWinner = computed(() => ({
  id: 'candidate-a',
  label: 'Experiment A',
  total: 406,
}))

const writebackTargets = computed(() => [
  {
    id: 'writingdesk',
    label: 'WritingDesk handoff',
    mode: 'bounded',
    summary: 'Surface the winning chapter experiment where the author already reviews and continues drafting.',
    boundary: 'Existing WritingDesk route only. No new draft engine.',
  },
  {
    id: 'prompt-control',
    label: 'Prompt Controls delta',
    mode: 'bounded',
    summary: 'Carry the selected experiment assumptions back into the existing prompt-control lane for future tuning.',
    boundary: 'Existing Prompt Controls route only. No new parameter service.',
  },
  {
    id: 'prompt-library',
    label: 'Prompt / template signal',
    mode: 'bounded',
    summary: 'Expose the reusable pattern-feature takeaways through the existing prompt library surface.',
    boundary: 'Existing Prompt Library route only. No new Pattern Library subsystem.',
  },
])

const goTo = (path: string) => {
  void router.push(path)
}
</script>
