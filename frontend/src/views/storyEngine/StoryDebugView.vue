<template>
  <div class="p-4 space-y-3">
    <div class="flex items-center justify-between">
      <div>
        <h2 class="text-lg font-semibold text-gray-900">StoryEngine Merged Context</h2>
        <p class="text-sm text-gray-600">獨立檢視 merged_context，方便調試多來源合併結果。</p>
      </div>
    </div>

    <p v-if="!mergedContext && !mergedContextText" class="text-sm text-gray-500">
      尚無 merged_context，可先在 StoryEngine 面板生成 Outline / Chapter 或 Debug Payload。
    </p>

    <div v-else class="space-y-2">
      <p v-if="mergedContextText" class="text-xs text-gray-600">Legacy merged_context_text: {{ mergedContextText }}</p>

      <section class="rounded border border-slate-200 px-3 py-2">
        <div class="flex items-center justify-between">
          <p class="text-sm font-semibold text-gray-800">Characters ({{ characterBlocks.length }})</p>
        </div>
        <div class="space-y-1 mt-1">
          <div v-for="char in characterBlocks" :key="char.id" class="text-xs text-gray-700">
            <strong>{{ char.name }}</strong>
            <span v-if="char.role" class="text-gray-500"> · {{ char.role }}</span>
            <span v-if="char.tags?.length" class="text-gray-500"> · {{ char.tags.join('、') }}</span>
            <span v-if="char.importance !== undefined && char.importance !== null" class="text-gray-500">
              · importance: {{ char.importance }}
            </span>
            <p v-if="char.profile_summary" class="text-[11px] text-gray-600">{{ char.profile_summary }}</p>
          </div>
          <p v-if="!characterBlocks.length" class="text-xs text-gray-500">無角色上下文</p>
        </div>
      </section>

      <section class="rounded border border-slate-200 px-3 py-2">
        <p class="text-sm font-semibold text-gray-800">Worldbook ({{ worldbookBlocks.length }})</p>
        <div v-for="(items, type) in worldbookGrouped" :key="type" class="mt-1">
          <p class="text-xs font-semibold text-gray-700">{{ type }} · {{ items.length }}</p>
          <ul class="list-disc list-inside text-[11px] text-gray-600">
            <li v-for="item in items" :key="item.id">
              <strong>{{ item.name }}</strong>
              <span v-if="item.summary"> — {{ item.summary }}</span>
              <span v-if="item.tags?.length" class="text-gray-500"> · {{ item.tags.join('、') }}</span>
            </li>
          </ul>
        </div>
        <p v-if="!worldbookBlocks.length" class="text-xs text-gray-500">無世界書上下文</p>
      </section>

      <section class="rounded border border-slate-200 px-3 py-2">
        <p class="text-sm font-semibold text-gray-800">Story</p>
        <div v-if="storyBlock" class="text-xs text-gray-700 space-y-1 mt-1">
          <p>
            <span v-if="storyBlock.title"><strong>Title:</strong> {{ storyBlock.title }}</span>
            <span v-if="storyBlock.chapter_id" class="ml-1">chapter_id: {{ storyBlock.chapter_id }}</span>
            <span v-if="storyBlock.outline_node_id" class="ml-1">outline_node_id: {{ storyBlock.outline_node_id }}</span>
          </p>
          <p v-if="storyBlock.summary"><strong>Summary:</strong> {{ storyBlock.summary }}</p>
          <p v-if="storyBlock.notes"><strong>Notes:</strong> {{ storyBlock.notes }}</p>
        </div>
        <p v-else class="text-xs text-gray-500">無故事上下文</p>
      </section>

      <section class="rounded border border-slate-200 px-3 py-2">
        <p class="text-sm font-semibold text-gray-800">RAG ({{ ragBlocks.length }})</p>
        <div v-if="ragBlocks.length" class="space-y-1 mt-1">
          <div v-for="snip in ragBlocks" :key="`${snip.doc_id}-${snip.chunk_id || '0'}`" class="text-xs text-gray-700">
            <p>
              <strong>{{ snip.doc_id }}</strong> / {{ snip.chunk_id || '—' }}
              <span class="text-gray-500 ml-1">
                hybrid: {{ (snip.hybrid_score ?? 0).toFixed(4) }},
                vector: {{ (snip.vector_score ?? 0).toFixed(4) }},
                keyword: {{ (snip.keyword_score ?? 0).toFixed(4) }}
              </span>
            </p>
            <p class="text-[11px] text-gray-600">{{ truncate(snip.content) }}</p>
          </div>
        </div>
        <p v-else class="text-xs text-gray-500">無 RAG 上下文</p>
      </section>

      <details class="rounded border border-slate-200 px-3 py-2">
        <summary class="cursor-pointer text-sm font-semibold text-gray-800">Raw merged_context JSON</summary>
        <pre class="text-[11px] text-gray-700 mt-2">{{ prettyJson(mergedContext) }}</pre>
      </details>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { storeToRefs } from 'pinia'
import { useStoryEngineDebugStore } from '@/stores/storyEngineDebug'
import type { WorldbookContextBlock } from '@/api/story'

const debugStore = useStoryEngineDebugStore()

const { mergedContext, mergedContextText, characterContextBlocks, worldbookContextBlocks, ragContextBlocks, storyContextBlock } =
  storeToRefs(debugStore)
const characterBlocks = characterContextBlocks
const worldbookBlocks = worldbookContextBlocks
const ragBlocks = ragContextBlocks
const storyBlock = storyContextBlock
const worldbookGrouped = computed<Record<string, WorldbookContextBlock[]>>(() => {
  const groups: Record<string, WorldbookContextBlock[]> = {}
  worldbookBlocks.value.forEach(block => {
    if (!groups[block.entity_type]) {
      groups[block.entity_type] = []
    }
    groups[block.entity_type].push(block)
  })
  return groups
})

const truncate = (text: string, limit = 160) => (text.length > limit ? `${text.slice(0, limit)}...` : text)
const prettyJson = (obj: unknown) => {
  try {
    return JSON.stringify(obj, null, 2)
  } catch {
    return String(obj)
  }
}
</script>
