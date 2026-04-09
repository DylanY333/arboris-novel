import axios from 'axios'

export type AssistantIntent =
  | 'research'
  | 'outline'
  | 'draft'
  | 'rewrite'
  | 'hook_repair'
  | 'prompt_review'
export type SafetyMode = 'snapshot_only' | 'execute_guarded'
export type HookStatus = 'open' | 'resolved' | 'overdue'

export interface OpenClawAssistantRequest {
  project_id: string
  novel_id?: string | null
  chapter_id?: string | null
  scene_id?: string | null
  intent: AssistantIntent
  payload_v3_ref: Record<string, unknown>
  constraints: Record<string, unknown>
  safety_mode: SafetyMode
}

export interface OpenClawToolCall {
  tool: string
  mode: string
  reason: string
  args: Record<string, unknown>
}

export interface OpenClawMemoryRead {
  scope: string
  ref: string
  reason: string
}

export interface MutationPlanRef {
  plan_id: string
  mode: string
  writeback: string
  requires_reviewer_verdict: boolean
}

export interface Rollbackability {
  status: string
  rollback_required: boolean
  snapshot_ref?: string | null
}

export interface HookAction {
  action: string
  hook_id?: string | null
  detail: Record<string, unknown>
}

export interface HookChainRecord {
  hook_id: string
  introduced_chapter: string
  intensity_score: number
  expected_resolve_chapter: string
  status: HookStatus
  resolve_chapter?: string | null
  payoff_type: string
  reader_retention_target: number
  linked_scene_ids: string[]
  created_at: string
  updated_at: string
}

export interface OpenClawAssistantResponse {
  intent: AssistantIntent
  intent_label_zh: string
  assistant_plan: string[]
  prompt_blocks: Array<Record<string, unknown>>
  tool_calls: OpenClawToolCall[]
  memory_reads: OpenClawMemoryRead[]
  risk_flags: string[]
  hook_actions: HookAction[]
  mutation_plan_ref: MutationPlanRef
  rollbackability: Rollbackability
  evidence_ref: Record<string, unknown>
  safety_mode: SafetyMode
}

export interface HookCreateRequest {
  introduced_chapter: string
  intensity_score: number
  expected_resolve_chapter: string
  payoff_type: string
  reader_retention_target: number
  linked_scene_ids: string[]
}

export const buildOpenClawAssistantPlan = async (payload: OpenClawAssistantRequest) => {
  const res = await axios.post<OpenClawAssistantResponse>('/api/openclaw/assistant', payload)
  return res.data
}

export const createHook = async (chapterId: string, payload: HookCreateRequest) => {
  const res = await axios.post<HookChainRecord>('/api/openclaw/hooks', payload, {
    params: { chapter_id: chapterId },
  })
  return res.data
}

export const fetchHookStats = async () => {
  const res = await axios.get('/api/openclaw/hooks/stats')
  return res.data
}

export const listHooks = async (status?: HookStatus): Promise<HookChainRecord[]> => {
  const res = await axios.get<HookChainRecord[]>('/api/openclaw/hooks', {
    params: status ? { status_filter: status } : undefined,
  })
  return Array.isArray(res.data) ? res.data : []
}

export const resolveHook = async (
  hookId: string,
  payload: { resolve_chapter: string; payoff_type?: string | null },
): Promise<HookChainRecord> => {
  const res = await axios.post<HookChainRecord>('/api/openclaw/hooks/' + hookId + '/resolve', payload)
  return res.data
}
