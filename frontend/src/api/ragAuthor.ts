import axios from 'axios'

export type SceneType =
  | 'intro'
  | 'confrontation'
  | 'reversal'
  | 'confession'
  | 'workplace_humiliation'
  | 'courtroom_battle'
  | 'family_conflict'
  | 'heist'
  | 'reunion'
  | 'trial'
  | 'resolution'

export type AuthorSceneTone = 'light' | 'serious' | 'dark' | 'comic' | 'high_drama' | 'tender' | 'cynical'

export type AuthorSceneRequest = {
  project_id: string
  novel_id?: string | null
  chapter_id?: string | null
  scene_type?: SceneType | string | null
  tone?: AuthorSceneTone | string | null
  stakes_level?: number | null
  outline_node_brief?: string | null
  focus_characters?: string[]
  world_tags?: string[]
  max_results?: number
  per_query_top_k?: number
  min_score?: number
}

export type AuthorRagHit = {
  doc_id: string
  chunk_id?: string | null
  chunk_index?: number | null
  content: string
  vector_score?: number | null
  keyword_score?: number | null
  hybrid_score?: number | null
  rerank_score?: number | null
  source_query_label?: string | null
  metadata?: Record<string, unknown> | null
}

export type AuthorRagPatternGroup = {
  id: string
  label: string
  description?: string | null
  hits: AuthorRagHit[]
  suggested_usage?: string | null
}

export type AuthorSceneRagResult = {
  project_id: string
  novel_id?: string | null
  chapter_id?: string | null
  scene_type?: string | null
  query_plan: Record<string, unknown>[]
  raw_hits: AuthorRagHit[]
  groups: AuthorRagPatternGroup[]
}

export const runAuthorSceneOrchestrator = async (payload: AuthorSceneRequest): Promise<AuthorSceneRagResult> => {
  const body: AuthorSceneRequest = {
    project_id: payload.project_id,
    novel_id: payload.novel_id ?? undefined,
    chapter_id: payload.chapter_id ?? undefined,
    scene_type: payload.scene_type ?? undefined,
    tone: payload.tone ?? undefined,
    stakes_level: payload.stakes_level ?? undefined,
    outline_node_brief: payload.outline_node_brief ?? undefined,
    focus_characters: payload.focus_characters ?? [],
    world_tags: payload.world_tags ?? [],
    max_results: payload.max_results ?? 20,
    per_query_top_k: payload.per_query_top_k ?? 16,
    min_score: payload.min_score ?? 0,
  }
  const res = await axios.post('/api/rag/author/scene', body)
  return res.data as AuthorSceneRagResult
}
