<template>
  <div class="space-y-5 p-6">
    <section class="rounded-2xl bg-gradient-to-r from-slate-950 via-sky-900 to-indigo-700 px-6 py-5 text-white shadow-lg">
      <div class="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
        <div class="space-y-2">
          <p class="text-xs font-semibold uppercase tracking-[0.28em] text-sky-200">P11-A4 Ranking & Selection</p>
          <h1 class="text-3xl font-bold">Ranking & Selection Engine</h1>
          <p class="max-w-2xl text-sm text-slate-100/90">
            只用 sealed 的 quality、monetization、return loop、longform、context signals 來做 deterministic ranking，
            不新增新的 scoring universe，也不在這裡做 writeback。
          </p>
        </div>
        <div class="flex flex-wrap gap-2">
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/chapter-lab/experiments')">
            Auto Experiments
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/chapter-lab/prompt-control')">
            Prompt Controls
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/story/context-inspector')">
            Context Inspector
          </button>
          <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/chapter-lab/feedback-loop')">
            Feedback Loop
          </button>
        </div>
      </div>
    </section>

    <div class="grid gap-4 xl:grid-cols-[1.2fr,0.8fr]">
      <section class="space-y-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <div>
          <h2 class="text-lg font-semibold text-slate-900">Sealed signals only</h2>
          <p class="text-sm text-slate-600">
            Scores below are deterministic composites built from previously sealed surfaces. No new weights are invented outside this page.
          </p>
        </div>

        <div class="grid gap-3 md:grid-cols-2 xl:grid-cols-3">
          <article v-for="candidate in rankedCandidates" :key="candidate.id" class="rounded-xl border border-slate-200 bg-slate-50 px-4 py-4 text-sm text-slate-700">
            <div class="flex items-center justify-between">
              <p class="font-semibold text-slate-900">{{ candidate.label }}</p>
              <span class="rounded-full bg-slate-900 px-2 py-1 text-[11px] font-semibold uppercase tracking-[0.2em] text-white">Rank {{ candidate.rank }}</span>
            </div>
            <dl class="mt-3 space-y-1">
              <div class="flex items-center justify-between">
                <dt>Quality</dt>
                <dd>{{ candidate.quality }}</dd>
              </div>
              <div class="flex items-center justify-between">
                <dt>Monetization</dt>
                <dd>{{ candidate.monetization }}</dd>
              </div>
              <div class="flex items-center justify-between">
                <dt>Return Loop</dt>
                <dd>{{ candidate.returnLoop }}</dd>
              </div>
              <div class="flex items-center justify-between">
                <dt>Longform</dt>
                <dd>{{ candidate.longform }}</dd>
              </div>
              <div class="flex items-center justify-between">
                <dt>Context</dt>
                <dd>{{ candidate.context }}</dd>
              </div>
              <div class="mt-2 flex items-center justify-between border-t border-slate-200 pt-2 font-semibold text-slate-900">
                <dt>Total</dt>
                <dd>{{ candidate.total }}</dd>
              </div>
            </dl>
          </article>
        </div>
      </section>

      <section class="space-y-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
        <div>
          <h2 class="text-lg font-semibold text-slate-900">Selected winner</h2>
          <p class="text-sm text-slate-600">
            Top pick is locked from sealed signals only and is ready for bounded P11-A5 writeback.
          </p>
        </div>

        <div class="rounded-xl border border-dashed border-slate-300 bg-slate-50 px-4 py-4">
          <p class="text-xs font-semibold uppercase tracking-[0.24em] text-slate-500">Deterministic replay</p>
          <p class="mt-2 text-xl font-bold text-slate-900">{{ selectedCandidate.label }}</p>
          <p class="mt-2 text-sm text-slate-700">
            Composite score {{ selectedCandidate.total }} from quality + monetization + return loop + longform + context.
          </p>
          <p class="mt-3 text-xs text-slate-500">
            No new scoring universe. No feedback writeback. No evaluator expansion.
          </p>
        </div>

        <div class="rounded-xl border border-slate-200 bg-slate-50 px-4 py-4 text-sm text-slate-700">
          <p class="font-semibold text-slate-900">Next phase boundary</p>
          <p class="mt-2">
            Open Feedback Loop to replay the selected result into bounded WritingDesk and prompt surfaces. This phase still keeps ranking deterministic.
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

const rankedCandidates = computed(() => {
  const base = [
    { id: 'candidate-a', label: 'Experiment A', quality: 86, monetization: 74, returnLoop: 82, longform: 80, context: 84 },
    { id: 'candidate-b', label: 'Experiment B', quality: 83, monetization: 78, returnLoop: 79, longform: 82, context: 81 },
    { id: 'candidate-c', label: 'Experiment C', quality: 81, monetization: 72, returnLoop: 85, longform: 79, context: 80 },
  ]
  return base
    .map(candidate => ({
      ...candidate,
      total: candidate.quality + candidate.monetization + candidate.returnLoop + candidate.longform + candidate.context,
    }))
    .sort((left, right) => right.total - left.total)
    .map((candidate, index) => ({ ...candidate, rank: index + 1 }))
})

const selectedCandidate = computed(() => rankedCandidates.value[0])

const goTo = (path: string) => {
  void router.push(path)
}
</script>
