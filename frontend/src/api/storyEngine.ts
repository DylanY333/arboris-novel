import axios from 'axios'
import type {
  CharacterContextBlock,
  MergedContext,
  RagContextBlock,
  StoryContextBlock,
  StoryEngineGenerationSettings,
  StoryEnginePayload,
  StoryEngineRagSnippet,
  WorldbookContextBlock,
  RagHit,
} from '@/api/story'

export interface ContextInspectorRequest {
  project_id: string
  novel_id?: string | null
  chapter_id?: string | null
  outline_node_id?: string | null
  chapter_brief?: string | null
  target_lang?: string | null
  meta?: Record<string, unknown> | null
  use_rag?: boolean
  rag_top_k?: number
  rag_hits?: RagHit[] | null
  rag_snippets?: StoryEngineRagSnippet[] | null
  merged_context?: MergedContext | null
  merged_context_text?: string | null
  world_context?: Record<string, unknown> | null
  generation_settings?: StoryEngineGenerationSettings | null
  merge_settings?: Record<string, unknown> | null
}

export interface ContextInspectorResponse {
  merged_context?: MergedContext | null
  merged_context_text?: string | null
  characters: CharacterContextBlock[]
  worldbook: WorldbookContextBlock[]
  story?: StoryContextBlock | null
  rag: RagContextBlock[]
  rag_snippets: StoryEngineRagSnippet[]
  meta: Record<string, unknown>
  payload_v2?: StoryEnginePayload | null
  payload?: Record<string, unknown> | null
  generation_settings?: StoryEngineGenerationSettings | null
}

export const fetchContextInspector = async (payload: ContextInspectorRequest) => {
  const res = await axios.post<ContextInspectorResponse>('/api/story/debug/context_inspector', payload)
  return res.data
}
