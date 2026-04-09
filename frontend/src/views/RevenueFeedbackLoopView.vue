<template>
        <div class="space-y-5 p-6">
          <section class="rounded-2xl bg-gradient-to-r from-slate-950 via-emerald-900 to-teal-700 px-6 py-5 text-white shadow-lg">
            <div class="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
              <div class="space-y-2">
                <p class="text-xs font-semibold uppercase tracking-[0.28em] text-emerald-200">P12-A5 Revenue Feedback Layer</p>
                <h1 class="text-3xl font-bold">Revenue Feedback Loop</h1>
                <p class="max-w-2xl text-sm text-slate-100/90">
                  This surface projects sealed P9 and P11 signals into a single-book revenue policy layer.
                  It remains read-only over upstream behavior and must not rewrite evaluator scoring,
                  monetization signals, revision behavior, or prompt execution semantics.
                </p>
              </div>
              <div class="flex flex-wrap gap-2">
                <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/chapter-lab/conversion-optimizer')">Conversion Optimizer</button>
        <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/chapter-lab/prompt-control')">Prompt Controls</button>
        <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/chapter-lab/feedback-loop')">Feedback Loop</button>
        <button class="rounded-full bg-white/15 px-4 py-2 text-sm font-semibold hover:bg-white/25" @click="goTo('/writing-desk')">WritingDesk</button>
              </div>
            </div>
          </section>

          <section class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm space-y-3">
            <div class="flex items-center justify-between">
              <div>
                <h2 class="text-lg font-semibold text-slate-900">Read-only source snapshot</h2>
                <p class="text-sm text-slate-600">
                  Snapshot state is read-only. Missing snapshots do not unlock fallback runtime or policy expansion.
                </p>
              </div>
              <button
                class="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm text-slate-700 hover:bg-slate-50"
                :disabled="snapshotLoading"
                @click="loadSnapshotIndex"
              >
                Refresh source snapshot
              </button>
            </div>

            <div v-if="snapshotLoading" class="text-sm text-slate-500">Loading WritingDesk snapshot index...</div>
            <div v-else-if="snapshotError" class="text-sm text-rose-600">{{ snapshotError }}</div>
            <div v-else class="grid gap-3 md:grid-cols-4">
              <div class="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3">
                <div class="text-xs text-slate-500">Snapshot count</div>
                <div class="mt-1 text-sm font-semibold text-slate-900">{{ snapshotCount }}</div>
              </div>
              <div class="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3">
                <div class="text-xs text-slate-500">Availability</div>
                <div class="mt-1 text-sm font-semibold text-slate-900">{{ snapshotAvailability }}</div>
              </div>
              <div class="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3">
                <div class="text-xs text-slate-500">Latest producer</div>
                <div class="mt-1 break-all text-sm font-semibold text-slate-900">
                  {{ latestSnapshot?.producer_task_id || 'none' }}
                </div>
              </div>
              <div class="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3">
                <div class="text-xs text-slate-500">Policy mode</div>
                <div class="mt-1 text-sm font-semibold text-slate-900">single_book_revenue_policy_layer</div>
              </div>
            </div>
          </section>

          <div class="grid gap-4 xl:grid-cols-[1.05fr,0.95fr]">
            <section class="space-y-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div>
                <h2 class="text-lg font-semibold text-slate-900">Sealed signal boundaries</h2>
                <p class="text-sm text-slate-600">
                  These surfaces are inputs only. P12 may aggregate them, but may not override their behavior.
                </p>
              </div>

              <div class="grid gap-3 md:grid-cols-2">
                <article
                  v-for="signal in sealedSignals"
                  :key="signal.id"
                  class="rounded-xl border border-slate-200 bg-slate-50 px-4 py-4 text-sm text-slate-700"
                >
                  <div class="flex items-center justify-between">
                    <p class="font-semibold text-slate-900">{{ signal.label }}</p>
                    <span class="rounded-full bg-slate-900 px-2 py-1 text-[11px] font-semibold uppercase tracking-[0.2em] text-white">
                      read-only
                    </span>
                  </div>
                  <p class="mt-3">{{ signal.summary }}</p>
                  <p class="mt-3 text-xs text-slate-500">{{ signal.boundary }}</p>
                </article>
              </div>
            </section>

            <section class="space-y-4 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
              <div>
                <h2 class="text-lg font-semibold text-slate-900">Policy presets</h2>
                <p class="text-sm text-slate-600">
                  Presets are deterministic policy projections only. They do not edit evaluators, prompts, or revision loops.
                </p>
              </div>

              <article
                v-for="preset in policyPresets"
                :key="preset.id"
                class="rounded-xl border border-emerald-200 bg-emerald-50/70 px-4 py-4 text-sm text-slate-700"
              >
                <div class="flex items-center justify-between gap-3">
                  <div>
                    <p class="font-semibold text-slate-900">{{ preset.label }}</p>
                    <p class="mt-1 text-xs uppercase tracking-[0.24em] text-emerald-700">{{ preset.mode }}</p>
                  </div>
                  <span class="rounded-full bg-white px-3 py-1 text-xs font-semibold text-emerald-700 shadow-sm">
                    {{ preset.signalWeight }}
                  </span>
                </div>
                <p class="mt-3">{{ preset.summary }}</p>
                <p class="mt-3 text-xs text-slate-500">Sources: {{ preset.sources.join(' / ') }}</p>
                <p class="mt-2 text-xs text-slate-500">Boundary: {{ preset.boundary }}</p>
              </article>
            </section>
          </div>

          <section class="rounded-xl border border-dashed border-slate-300 bg-slate-50 px-4 py-4 text-sm text-slate-700">
            <p class="font-semibold text-slate-900">Hard locks</p>
            <ul class="mt-3 list-disc space-y-1 pl-5">
              <li>`SEALED_SIGNAL_READONLY=1`</li>
              <li>`NO_P9_P11_BEHAVIOR_OVERRIDE=1`</li>
              <li>`NO_BACKEND_MONETIZATION_REWRITE_EXPANSION=1`</li>
              <li>`NO_CHECKOUT_OR_PUBLISHER_PLATFORM=1`</li>
            </ul>
          </section>
        </div>
      </template>

      <script setup lang="ts">
      import { computed, onMounted, ref } from 'vue'
      import { useRouter } from 'vue-router'

      import { WritingDeskSnapshotsAPI, type WritingDeskSnapshotIndex } from '@/api/writingdeskSnapshots'

      const router = useRouter()

      const snapshotIndex = ref<WritingDeskSnapshotIndex | null>(null)
      const snapshotLoading = ref(false)
      const snapshotError = ref<string | null>(null)

      const snapshotCount = computed(() => snapshotIndex.value?.snapshots?.length ?? 0)
      const latestSnapshot = computed(() => snapshotIndex.value?.snapshots?.[0] ?? null)
      const snapshotAvailability = computed(() => snapshotIndex.value?.availability ?? 'missing')

      const sealedSignals = computed(() => [
        {
  id: 'p12-a3-pricing-strategy',
  label: 'P12-A3 pricing strategy',
  summary: 'Read sealed pricing policy presets as candidate writeback payloads.',
  boundary: 'No pricing behavior override.',
},
{
  id: 'p12-a4-conversion-optimizer',
  label: 'P12-A4 conversion optimizer',
  summary: 'Project conversion winners into bounded writeback targets.',
  boundary: 'No new optimizer runtime.',
},
{
  id: 'p11-feedback-loop',
  label: 'P11 feedback loop',
  summary: 'Reuse existing bounded feedback surfaces only.',
  boundary: 'No new write path.',
},
{
  id: 'p11-prompt-control',
  label: 'P11 prompt control',
  summary: 'Limit writeback to existing prompt/template/control surfaces.',
  boundary: 'No prompt execution override.',
},
      ])

      const policyPresets = computed(() => [
        {
  id: 'prompt-sync',
  label: 'Prompt Sync',
  mode: 'bounded-writeback',
  signalWeight: 'prompt-safe',
  summary: 'Prepare prompt-surface writeback bundles from sealed revenue policy winners.',
  sources: ["P12-A3 pricing strategy", "P12-A4 conversion optimizer", "P11 prompt control"],
  boundary: 'No new prompt family or execution semantics.',
},
{
  id: 'template-sync',
  label: 'Template Sync',
  mode: 'bounded-writeback',
  signalWeight: 'template-safe',
  summary: 'Map approved revenue policy presets into existing template surfaces only.',
  sources: ["P12-A3 pricing strategy", "P11 feedback loop", "WritingDesk snapshots"],
  boundary: 'No new template subsystem.',
},
{
  id: 'control-surface-sync',
  label: 'Control Surface Sync',
  mode: 'bounded-writeback',
  signalWeight: 'control-safe',
  summary: 'Project approved revenue policy outcomes into existing control surfaces with no new write paths.',
  sources: ["P12-A4 conversion optimizer", "P11 feedback loop", "P11 prompt control"],
  boundary: 'P12 terminates at A5 QA.',
},
      ])

      const loadSnapshotIndex = async () => {
        snapshotLoading.value = true
        snapshotError.value = null
        try {
          snapshotIndex.value = await WritingDeskSnapshotsAPI.getIndex()
        } catch (err) {
          snapshotError.value = err instanceof Error ? err.message : 'Failed to load snapshot index'
        } finally {
          snapshotLoading.value = false
        }
      }

      const goTo = (path: string) => {
        void router.push(path)
      }

      onMounted(() => {
        void loadSnapshotIndex()
      })
      </script>
