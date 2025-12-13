import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import type {
  CharacterContextBlock,
  DebugPayloadResponse,
  MergedContext,
  RagContextBlock,
  StoryContextBlock,
  StoryEnginePayload,
  StoryEngineResponseBase,
  WorldbookContextBlock,
} from '@/api/story'

export const useStoryEngineDebugStore = defineStore('story-engine-debug', () => {
  const payloadV2 = ref<StoryEnginePayload | null>(null)

  const mergedContext = computed<MergedContext | null>(() => payloadV2.value?.merged_context ?? null)
  const mergedContextText = computed(() => payloadV2.value?.merged_context_text ?? '')
  const mergedContextMeta = computed<Record<string, unknown> | null>(() => mergedContext.value?.meta ?? null)
  const characterContextBlocks = computed<CharacterContextBlock[]>(() => mergedContext.value?.characters ?? [])
  const worldbookContextBlocks = computed<WorldbookContextBlock[]>(() => mergedContext.value?.worldbook ?? [])
  const ragContextBlocks = computed<RagContextBlock[]>(() => mergedContext.value?.rag ?? [])
  const storyContextBlock = computed<StoryContextBlock | null>(() => mergedContext.value?.story ?? null)

  const setPayload = (payload: StoryEnginePayload | null | undefined) => {
    payloadV2.value = payload ?? null
  }

  const setFromResponse = (response: StoryEngineResponseBase | null | undefined) => {
    setPayload(response?.payload_v2 ?? null)
  }

  const setFromDebugPayload = (debugPayload: DebugPayloadResponse | null | undefined) => {
    const payload = (debugPayload?.payload?.payload_v2 as StoryEnginePayload | undefined) ?? null
    setPayload(payload)
  }

  const reset = () => {
    payloadV2.value = null
  }

  return {
    payloadV2,
    mergedContext,
    mergedContextText,
    mergedContextMeta,
    characterContextBlocks,
    worldbookContextBlocks,
    ragContextBlocks,
    storyContextBlock,
    setPayload,
    setFromResponse,
    setFromDebugPayload,
    reset,
  }
})
