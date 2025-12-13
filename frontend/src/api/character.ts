import axios from 'axios'

export interface CITAFItem {
  id?: string
  label: string
  description?: string
  examples?: string[]
  strength?: number
  tags?: string[]
}

export interface CITAFSummary {
  core_conflict?: string
  fatal_flaw?: string
  growth_arc_hint?: string
  theme_links?: string[]
}

export interface CITAFv2 {
  contradictions: CITAFItem[]
  instincts: CITAFItem[]
  triggers: CITAFItem[]
  aspirations: CITAFItem[]
  fears: CITAFItem[]
  summary?: CITAFSummary
}

export interface CharacterStorySignals {
  is_protagonist: boolean
  is_antagonist: boolean
  is_love_interest: boolean
  importance_level?: number
  pov_weight?: number
  screen_time_level?: string
}

export interface CharacterProfile {
  id: string
  project_id?: string
  novel_id?: string
  name: string
  zh_name?: string
  alias?: string
  gender?: string
  age?: number
  age_label?: string
  role?: string
  archetype?: string
  brief?: string
  biography?: string
  appearance?: string
  occupation?: string
  background?: string
  tags?: string[]
  citaf: CITAFv2
  story_signals?: CharacterStorySignals
  created_at?: string
  updated_at?: string
}

export type CreateCharacterPayload = Omit<CharacterProfile, 'id' | 'created_at' | 'updated_at'>
export type UpdateCharacterPayload = Partial<CreateCharacterPayload>

export const fetchCharacters = async (params?: {
  projectId?: string
  novelId?: string
}): Promise<CharacterProfile[]> => {
  const res = await axios.get<CharacterProfile[]>('/api/character', {
    params: {
      project_id: params?.projectId,
      novel_id: params?.novelId,
    },
  })
  return res.data
}

export const fetchCharacter = async (id: string): Promise<CharacterProfile> => {
  const res = await axios.get<CharacterProfile>(`/api/character/${encodeURIComponent(id)}`)
  return res.data
}

export const createCharacter = async (payload: CreateCharacterPayload): Promise<CharacterProfile> => {
  const res = await axios.post<CharacterProfile>('/api/character', payload)
  return res.data
}

export const updateCharacter = async (
  id: string,
  payload: UpdateCharacterPayload,
): Promise<CharacterProfile> => {
  const res = await axios.put<CharacterProfile>(`/api/character/${encodeURIComponent(id)}`, payload)
  return res.data
}

export const deleteCharacter = async (id: string): Promise<void> => {
  await axios.delete(`/api/character/${encodeURIComponent(id)}`)
}
