// NS-CHAR-004: Character CITAF frontend integration (Store + View)

import axios from 'axios'

export interface CITAFSignals {
  contradictions: string[]
  instincts: string[]
  triggers: string[]
  aspirations: string[]
  fears: string[]
}

export interface CharacterProfilePatch {
  identity_core?: Record<string, unknown> | null
  psychology?: Record<string, unknown> | null
  voice?: Record<string, unknown> | null
  citaf?: CITAFSignals | null
  tags?: string[] | null
}

export interface CharacterAnalysisResult {
  patch: CharacterProfilePatch
  citaf: CITAFSignals
}

export interface CharacterAnalyzeRequest {
  character_name?: string
  raw_text: string
}

export const analyzeCharacter = async (
  payload: CharacterAnalyzeRequest
): Promise<CharacterAnalysisResult> => {
  const res = await axios.post('/api/characters/analyze', payload)
  return res.data
}
