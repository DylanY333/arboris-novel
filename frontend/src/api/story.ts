import axios from 'axios'

export type StylePrefs = Record<string, unknown> | null

export interface RagHit {
  doc_id: string
  chunk_id?: string | null
  content: string
  vector_score?: number | null
  keyword_score?: number | null
  hybrid_score?: number | null
  metadata?: Record<string, unknown> | null
}

export interface RagDebug {
  backend?: string | null
  query?: string | null
  top_k?: number | null
  alpha?: number | null
  hit_count?: number | null
  elapsed_ms?: number | null
}

export interface StoryEngineMetaPayload {
  project_id: string
  novel_id?: string | null
  chapter_id?: string | null
  [key: string]: unknown
}

export interface StoryEngineCharacterStub {
  id: string
  name: string
  role?: string | null
  tags?: string[] | null
  importance?: number | null
}

export interface StoryEngineRagSnippet {
  doc_id: string
  chunk_id?: string | null
  content: string
  vector_score?: number | null
  keyword_score?: number | null
  hybrid_score?: number | null
  metadata?: Record<string, unknown> | null
}

export interface StoryEngineGenerationSettings {
  model?: string | null
  temperature: number
  top_p: number
  max_tokens?: number | null
}

export interface CharacterContextBlock {
  id: string
  name: string
  role?: string | null
  tags?: string[] | null
  importance?: number | null
  profile_summary?: string | null
  citaf_signals?: Record<string, string[]> | null
}

export interface WorldbookContextBlock {
  id: string
  name: string
  entity_type: string
  summary?: string | null
  tags?: string[] | null
}

export interface StoryContextBlock {
  chapter_id?: string | null
  outline_node_id?: string | null
  title?: string | null
  summary?: string | null
  notes?: string | null
  meta?: Record<string, unknown> | null
}

export interface RagContextBlock {
  doc_id: string
  chunk_id?: string | null
  content: string
  vector_score?: number | null
  keyword_score?: number | null
  hybrid_score?: number | null
  metadata?: Record<string, unknown> | null
}

export interface MergedContext {
  characters: CharacterContextBlock[]
  worldbook: WorldbookContextBlock[]
  story?: StoryContextBlock | null
  rag: RagContextBlock[]
  meta?: Record<string, unknown> | null
}

export interface StoryEnginePayload {
  meta: StoryEngineMetaPayload
  character_team: StoryEngineCharacterStub[]
  merged_context_text?: string | null
  merged_context?: MergedContext | null
  rag_snippets: StoryEngineRagSnippet[]
  generation_settings: StoryEngineGenerationSettings
}

export interface StoryEngineResponseBase {
  rag_hits?: RagHit[] | null
  rag_debug?: RagDebug | null
  meta?: Record<string, unknown>
  payload_debug?: Record<string, unknown> | null
  payload_v2?: StoryEnginePayload | null
  generation_settings?: StoryEngineGenerationSettings | null
}

export interface OutlineNode {
  id: string
  title: string
  summary?: string | null
}

export type OutlineRequest = {
  project_id: string
  novel_id?: string | null
  idea: string
  target_lang: string
  style_prefs?: StylePrefs
  use_rag?: boolean
  rag_top_k?: number
  meta?: Record<string, unknown> | null
  generation_settings?: StoryEngineGenerationSettings | null
}

export type ChapterRequest = {
  project_id: string
  novel_id?: string | null
  chapter_id?: string | null
  outline_node_id?: string | null
  chapter_brief: string
  target_lang: string
  style_prefs?: StylePrefs
  use_rag?: boolean
  rag_top_k?: number
  meta?: Record<string, unknown> | null
  generation_settings?: StoryEngineGenerationSettings | null
}

export type DebugPayloadRequest = {
  project_id: string
  novel_id?: string | null
  chapter_id?: string | null
  outline_node_id?: string | null
  chapter_brief: string
  target_lang: string
  style_prefs?: StylePrefs
  use_rag?: boolean
  rag_top_k?: number
  meta?: Record<string, unknown> | null
  generation_settings?: StoryEngineGenerationSettings | null
}

export type RagSnippet = {
  document_id?: string | null
  chunk_id?: string | number | null
  text: string
  score?: number | null
  metadata?: Record<string, unknown> | null
}

export type RagPayloadResponse = {
  user_prompt: string
  rag_snippets: RagSnippet[]
  base_payload?: Record<string, unknown> | null
}

export interface OutlineResponse extends StoryEngineResponseBase {
  outline_id: string
  outline: OutlineNode[]
  created_at: string
}

export interface ChapterResponse extends StoryEngineResponseBase {
  chapter_id: string
  text: string
  created_at: string
}

export interface DebugPayloadResponse {
  payload: Record<string, unknown>
  generation_settings?: StoryEngineGenerationSettings | null
}

export const postOutline = async (payload: OutlineRequest) => {
  const res = await axios.post<OutlineResponse>('/api/story/outline', payload)
  return res.data
}

export const postChapter = async (payload: ChapterRequest) => {
  const res = await axios.post<ChapterResponse>('/api/story/chapter', payload)
  return res.data
}

export const postDebugPayload = async (payload: DebugPayloadRequest) => {
  const res = await axios.post<DebugPayloadResponse>('/api/story/debug/payload', payload)
  return res.data as DebugPayloadResponse
}

export const postRagPayload = async (payload: ChapterRequest) => {
  const res = await axios.post('/api/story/rag-payload', payload)
  return res.data as RagPayloadResponse
}
