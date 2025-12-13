import axios from 'axios'
import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import type { CharacterAnalysisResult, CharacterAnalyzeRequest, CharacterProfilePatch } from '@/api/characters'
import { analyzeCharacter } from '@/api/characters'
import type { CharacterProfile } from './characterProfiles'

export interface CitafAnalysisInput {
  text: string
  characterId?: string | null
}

export interface CitafAnalysisResult {
  identity: Record<string, unknown> | null
  drives: {
    aspirations?: string[]
    fears?: string[]
    instincts?: string[]
    triggers?: string[]
    [key: string]: unknown
  } | null
  contradictions: string[] | null
  voice: Record<string, unknown> | null
}

export interface CitafPatchSuggestion {
  patch: CharacterProfilePatch
  patched_profile?: CharacterProfile | null
  summary?: string | null
}

export interface CitafPatchApplyResult {
  success: boolean
  message: string
  patchedProfile: CharacterProfile | null
}

const normalizeAnalysis = (raw: CharacterAnalysisResult): CitafAnalysisResult => ({
  identity: raw.patch.identity_core ?? null,
  drives: {
    aspirations: Array.isArray(raw.citaf?.aspirations) ? raw.citaf.aspirations : [],
    fears: Array.isArray(raw.citaf?.fears) ? raw.citaf.fears : [],
    instincts: Array.isArray(raw.citaf?.instincts) ? raw.citaf.instincts : [],
    triggers: Array.isArray(raw.citaf?.triggers) ? raw.citaf.triggers : [],
  },
  contradictions: Array.isArray(raw.citaf?.contradictions) ? raw.citaf.contradictions : [],
  voice: raw.patch.voice ?? null,
})

const extractErrorMessage = (err: unknown, fallback: string) =>
  (err as { response?: { data?: { detail?: string } }; message?: string })?.response?.data?.detail ||
  (err as { message?: string }).message ||
  fallback

export const useCharacterCitafStore = defineStore('characterCitaf', () => {
  const sourceText = ref('')
  const analysisResult = ref<CitafAnalysisResult | null>(null)
  const patchSuggestion = ref<CitafPatchSuggestion | null>(null)
  const lastApplyResult = ref<CitafPatchApplyResult | null>(null)
  const targetCharacterId = ref<string | null>(null)
  const isAnalyzing = ref(false)
  const isApplying = ref(false)
  const error = ref<string | null>(null)

  const setTargetCharacter = (characterId: string | null) => {
    targetCharacterId.value = characterId
  }

  const setSourceText = (text: string) => {
    sourceText.value = text
  }

  const resetCitafState = () => {
    analysisResult.value = null
    patchSuggestion.value = null
    lastApplyResult.value = null
    error.value = null
    isAnalyzing.value = false
    isApplying.value = false
    sourceText.value = ''
  }

  const runCitafAnalysis = async (options?: { characterName?: string | null }) => {
    if (!sourceText.value.trim()) {
      error.value = '請先輸入要分析的文本'
      return null
    }
    isAnalyzing.value = true
    error.value = null
    lastApplyResult.value = null
    try {
      const payload: CharacterAnalyzeRequest & { character_id?: string } = {
        raw_text: sourceText.value,
      }
      if (options?.characterName?.trim()) {
        payload.character_name = options.characterName.trim()
      }
      if (targetCharacterId.value) {
        payload.character_id = targetCharacterId.value
      }
      const data = await analyzeCharacter(payload)
      analysisResult.value = normalizeAnalysis(data)
      patchSuggestion.value = {
        patch: data.patch as CharacterProfilePatch,
        patched_profile: null,
        summary: null,
      }
      return data
    } catch (err) {
      error.value = extractErrorMessage(err, '分析失敗，請稍後重試')
      return null
    } finally {
      isAnalyzing.value = false
    }
  }

  const applyPatchToCurrentCharacter = async () => {
    if (!targetCharacterId.value) {
      const message = '請先選擇角色'
      error.value = message
      lastApplyResult.value = { success: false, message, patchedProfile: null }
      return null
    }

    if (!patchSuggestion.value?.patch) {
      const message = '沒有可套用的 Patch'
      error.value = message
      lastApplyResult.value = { success: false, message, patchedProfile: null }
      return null
    }

    isApplying.value = true
    error.value = null
    try {
      const res = await axios.patch(
        `/api/characters/${encodeURIComponent(targetCharacterId.value)}/patch`,
        patchSuggestion.value.patch
      )
      const patchedProfile = res.data as CharacterProfile
      lastApplyResult.value = {
        success: true,
        message: '已套用 Patch',
        patchedProfile,
      }
      return patchedProfile
    } catch (err) {
      const message = extractErrorMessage(err, '套用 Patch 失敗')
      error.value = message
      lastApplyResult.value = { success: false, message, patchedProfile: null }
      return null
    } finally {
      isApplying.value = false
    }
  }

  const canApplyPatch = computed(
    () => Boolean(targetCharacterId.value && patchSuggestion.value?.patch) && !isApplying.value
  )

  return {
    sourceText,
    analysisResult,
    patchSuggestion,
    lastApplyResult,
    targetCharacterId,
    isAnalyzing,
    isApplying,
    error,
    setTargetCharacter,
    setSourceText,
    resetCitafState,
    runCitafAnalysis,
    applyPatchToCurrentCharacter,
    canApplyPatch,
  }
})
