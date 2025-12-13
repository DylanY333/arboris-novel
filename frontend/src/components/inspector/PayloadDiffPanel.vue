<template>
  <div class="space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-200 bg-white px-3 py-2 shadow-sm">
      <div class="flex flex-wrap items-center gap-2">
        <button
          class="rounded-lg bg-amber-600 px-3 py-1.5 text-sm font-semibold text-white shadow hover:bg-amber-700 disabled:cursor-not-allowed disabled:bg-amber-300"
          :disabled="isSyncing || !inspectorPayload"
          @click="setFromInspector('left')"
        >
          從 Inspector 填入左側
        </button>
        <button
          class="rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-semibold text-slate-700 hover:bg-slate-50"
          @click="clearSide('left')"
        >
          清空左側
        </button>
      </div>
      <p class="text-xs text-slate-600">可手動貼上 JSON，或從 Context Inspector 一鍵填入。</p>
      <div class="flex flex-wrap items-center gap-2">
        <button
          class="rounded-lg bg-emerald-600 px-3 py-1.5 text-sm font-semibold text-white shadow hover:bg-emerald-700 disabled:cursor-not-allowed disabled:bg-emerald-300"
          :disabled="isSyncing || !inspectorPayload"
          @click="setFromInspector('right')"
        >
          從 Inspector 填入右側
        </button>
        <button
          class="rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-semibold text-slate-700 hover:bg-slate-50"
          @click="clearSide('right')"
        >
          清空右側
        </button>
      </div>
    </div>

    <div class="grid gap-3 lg:grid-cols-2">
      <div class="flex flex-col gap-2 rounded-lg border border-slate-200 bg-white p-3 shadow-sm">
        <div class="flex items-center justify-between">
          <p class="text-sm font-semibold text-slate-800">左側 Payload</p>
          <span class="text-[11px] uppercase text-slate-500">source: {{ diffStore.leftSource }}</span>
        </div>
        <textarea
          v-model="leftRaw"
          class="min-h-[200px] w-full rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 font-mono text-sm leading-relaxed text-slate-800 shadow-inner focus:border-amber-500 focus:outline-none"
          placeholder='{"a": 1, "b": 2}'
        />
        <p v-if="diffStore.leftParseError" class="text-xs text-rose-600">左側 JSON 解析失敗：{{ diffStore.leftParseError }}</p>
      </div>

      <div class="flex flex-col gap-2 rounded-lg border border-slate-200 bg-white p-3 shadow-sm">
        <div class="flex items-center justify-between">
          <p class="text-sm font-semibold text-slate-800">右側 Payload</p>
          <span class="text-[11px] uppercase text-slate-500">source: {{ diffStore.rightSource }}</span>
        </div>
        <textarea
          v-model="rightRaw"
          class="min-h-[200px] w-full rounded-lg border border-slate-200 bg-slate-50 px-3 py-2 font-mono text-sm leading-relaxed text-slate-800 shadow-inner focus:border-emerald-500 focus:outline-none"
          placeholder='{"a": 1, "b": 3}'
        />
        <p v-if="diffStore.rightParseError" class="text-xs text-rose-600">右側 JSON 解析失敗：{{ diffStore.rightParseError }}</p>
      </div>
    </div>

    <div class="rounded-lg border border-slate-200 bg-white shadow-sm">
      <div class="flex items-center justify-between border-b border-slate-100 bg-slate-50 px-3 py-2">
        <p class="text-sm font-semibold text-slate-800">Diff 結果</p>
        <span class="text-xs text-slate-600">
          {{ diffStore.hasDiff ? '左右有差異' : '內容相同或尚未輸入' }}
        </span>
      </div>
      <div v-if="!diffRows.length" class="px-3 py-2 text-xs text-slate-600">請先輸入或帶入 JSON。</div>
      <div v-else class="divide-y divide-slate-100">
        <div
          v-for="(row, idx) in diffRows"
          :key="idx"
          class="grid grid-cols-2 text-[12px] font-mono leading-relaxed"
        >
          <div
            class="flex items-start gap-2 px-3 py-1"
            :class="row.changed ? 'bg-yellow-50' : ''"
          >
            <span class="w-10 text-right text-slate-400">{{ idx + 1 }}</span>
            <pre class="flex-1 whitespace-pre-wrap text-slate-800">{{ row.left }}</pre>
          </div>
          <div
            class="flex items-start gap-2 border-l border-slate-100 px-3 py-1"
            :class="row.changed ? 'bg-yellow-50' : ''"
          >
            <span class="w-10 text-right text-slate-400">{{ idx + 1 }}</span>
            <pre class="flex-1 whitespace-pre-wrap text-slate-800">{{ row.right }}</pre>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { storeToRefs } from 'pinia'
import { useStoryContextInspectorStore } from '@/stores/storyContextInspectorStore'
import { useStoryPayloadDiffStore } from '@/stores/storyPayloadDiffStore'

type Side = 'left' | 'right'

const inspectorStore = useStoryContextInspectorStore()
const { data: inspectorData } = storeToRefs(inspectorStore)
const diffStore = useStoryPayloadDiffStore()

const inspectorPayload = computed<unknown | null>(() => {
  const payload = inspectorData.value
  if (!payload) return null
  const payloadV2 = (payload as { payload_v2?: unknown | null }).payload_v2
  if (payloadV2 !== undefined && payloadV2 !== null) return payloadV2
  const legacyPayload = (payload as { payload?: unknown | null }).payload
  return legacyPayload ?? null
})

const leftRaw = computed({
  get: () => diffStore.leftRaw ?? '',
  set: (value: string) => diffStore.setLeftRaw(value),
})

const rightRaw = computed({
  get: () => diffStore.rightRaw ?? '',
  set: (value: string) => diffStore.setRightRaw(value),
})

const formatPretty = (raw: string | null): string => {
  if (!raw) return ''
  try {
    const parsed = JSON.parse(raw)
    return JSON.stringify(parsed, null, 2)
  } catch (err) {
    return raw
  }
}

const leftLines = computed(() => {
  const content = formatPretty(diffStore.leftRaw)
  return content ? content.split('\n') : []
})

const rightLines = computed(() => {
  const content = formatPretty(diffStore.rightRaw)
  return content ? content.split('\n') : []
})

const diffRows = computed(() => {
  const maxLength = Math.max(leftLines.value.length, rightLines.value.length)
  return Array.from({ length: maxLength }).map((_, idx) => {
    const leftLine = leftLines.value[idx] ?? ''
    const rightLine = rightLines.value[idx] ?? ''
    return {
      left: leftLine,
      right: rightLine,
      changed: leftLine !== rightLine,
    }
  })
})

const isSyncing = computed(() => diffStore.isSyncingFromInspector)

const setFromInspector = (side: Side) => {
  if (side === 'left') {
    diffStore.setLeftFromInspector(inspectorPayload.value)
  } else {
    diffStore.setRightFromInspector(inspectorPayload.value)
  }
}

const clearSide = (side: Side) => {
  if (side === 'left') {
    diffStore.setLeftRaw('')
  } else {
    diffStore.setRightRaw('')
  }
}
</script>
