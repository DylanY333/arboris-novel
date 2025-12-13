import { defineStore } from 'pinia'
import { ref } from 'vue'
import {
  postOutline,
  postChapter,
  postDebugPayload,
  type OutlineRequest,
  type ChapterRequest,
  type DebugPayloadRequest,
  type StoryEngineResponseBase,
  type StoryEngineGenerationSettings,
} from '@/api/story'

type AnyResult = StoryEngineResponseBase | Record<string, unknown> | string | null

export interface StorySelectedCharacter {
  id: string
  name: string | null
  context: string | null
}

export type GenerationPresetKey = 'stable' | 'creative' | 'custom'

export type GenerationPreset = {
  key: GenerationPresetKey
  name: string
  description: string
  settings: StoryEngineGenerationSettings
}

export const useStoryEngineStore = defineStore('story-engine', () => {
  const outlineResult = ref<AnyResult>(null)
  const chapterResult = ref<AnyResult>(null)
  const polishResult = ref<AnyResult>(null)
  const worldbuildResult = ref<AnyResult>(null)
  const brainstormResult = ref<AnyResult>(null)
  const evalResult = ref<AnyResult>(null)
  const payloadPreview = ref<AnyResult>(null)
  const loading = ref(false)
  const error = ref<string | null>(null)
  const lastError = ref<string | null>(null)
  const isLoading = ref(false)
  const currentAction = ref<'outline' | 'chapter' | 'polish' | 'worldbuild' | 'brainstorm' | 'eval' | 'debug' | null>(null)
  const selectedCharacterId = ref<string | null>(null)
  const selectedCharacterName = ref<string | null>(null)
  const selectedCharacterContext = ref<string | null>(null)
  const selectedCharacters = ref<StorySelectedCharacter[]>([])
  const generationSettings = ref<StoryEngineGenerationSettings>({
    model: 'gpt-4o-mini',
    temperature: 0.45,
    top_p: 0.9,
    max_tokens: 1500,
  })
  const generationPresets = ref<GenerationPreset[]>([
    {
      key: 'stable',
      name: 'Stable',
      description: '穩定輸出，較少漂移',
      settings: { model: 'gpt-4o-mini', temperature: 0.45, top_p: 0.9, max_tokens: 1500 },
    },
    {
      key: 'creative',
      name: 'Creative',
      description: '更多樣化與驚喜',
      settings: { model: 'gpt-4o-mini', temperature: 0.75, top_p: 0.95, max_tokens: 1600 },
    },
  ])
  const activeGenerationPreset = ref<GenerationPresetKey>('stable')

  const setGenerationPreset = (key: GenerationPresetKey) => {
    const preset = generationPresets.value.find(item => item.key === key)
    if (!preset) {
      activeGenerationPreset.value = 'custom'
      return
    }
    generationSettings.value = { ...generationSettings.value, ...preset.settings }
    activeGenerationPreset.value = key
  }

  const updateGenerationSetting = <K extends keyof StoryEngineGenerationSettings>(
    key: K,
    value: StoryEngineGenerationSettings[K]
  ) => {
    generationSettings.value = { ...generationSettings.value, [key]: value }
    activeGenerationPreset.value = 'custom'
  }

  const getGenerationSettingsPayload = (): StoryEngineGenerationSettings => ({
    ...generationSettings.value,
  })

  const attachGenerationSettings = <T extends OutlineRequest | ChapterRequest | DebugPayloadRequest>(payload: T) => ({
    ...payload,
    generation_settings: getGenerationSettingsPayload(),
  })

  const post = async (url: string, payload: unknown) => {
    loading.value = true
    isLoading.value = true
    error.value = null
    lastError.value = null
    try {
      if (url === '/api/story/outline') return await postOutline(payload as OutlineRequest)
      if (url === '/api/story/chapter') return await postChapter(payload as ChapterRequest)
      if (url === '/api/story/debug/payload') return await postDebugPayload(payload as DebugPayloadRequest)
      throw new Error(`Unsupported url: ${url}`)
    } catch (err: any) {
      console.error(`[StoryEngine] ${url} 调用失败`, err)
      const msg = err?.response?.data?.detail || err?.message || '调用失败'
      error.value = msg
      lastError.value = msg
      throw err
    } finally {
      loading.value = false
      isLoading.value = false
    }
  }

  const generateOutline = async (payload: unknown) => {
    currentAction.value = 'outline'
    try {
      outlineResult.value = await post('/api/story/outline', attachGenerationSettings(payload as OutlineRequest))
      return outlineResult.value
    } finally {
      currentAction.value = null
    }
  }

  const runGenerateOutline = async (payload: OutlineRequest) => generateOutline(payload)

  const generateChapter = async (payload: unknown) => {
    currentAction.value = 'chapter'
    try {
      chapterResult.value = await post('/api/story/chapter', attachGenerationSettings(payload as ChapterRequest))
      return chapterResult.value
    } finally {
      currentAction.value = null
    }
  }

  const runGenerateChapter = async (payload: ChapterRequest) => generateChapter(payload)

  const fetchDebugPayload = async (payload: DebugPayloadRequest) => {
    currentAction.value = 'debug'
    try {
      payloadPreview.value = await post('/api/story/debug/payload', attachGenerationSettings(payload))
      return payloadPreview.value
    } finally {
      currentAction.value = null
    }
  }

  const polishText = async (payload: unknown) => {
    currentAction.value = 'polish'
    try {
      polishResult.value = await post('/api/story/polish', payload)
      return polishResult.value
    } finally {
      currentAction.value = null
    }
  }

  const worldbuild = async (payload: unknown) => {
    currentAction.value = 'worldbuild'
    try {
      worldbuildResult.value = await post('/api/story/worldbuild', payload)
      return worldbuildResult.value
    } finally {
      currentAction.value = null
    }
  }

  const brainstorm = async (payload: unknown) => {
    currentAction.value = 'brainstorm'
    try {
      brainstormResult.value = await post('/api/story/brainstorm', payload)
      return brainstormResult.value
    } finally {
      currentAction.value = null
    }
  }

  const evalText = async (payload: unknown) => {
    currentAction.value = 'eval'
    try {
      evalResult.value = await post('/api/story/eval', payload)
      return evalResult.value
    } finally {
      currentAction.value = null
    }
  }

  const setSelectedCharacter = (id: string | null, name: string | null) => {
    selectedCharacterId.value = id
    selectedCharacterName.value = name
  }

  const setSelectedCharacterContext = (context: string | null) => {
    selectedCharacterContext.value = context
  }

  const addSelectedCharacter = (char: StorySelectedCharacter) => {
    if (!char.id) return
    const exists = selectedCharacters.value.find(item => item.id === char.id)
    if (exists) {
      exists.name = char.name
      exists.context = char.context
      return
    }
    if (selectedCharacters.value.length >= 3) return
    selectedCharacters.value.push({ ...char })
  }

  const removeSelectedCharacter = (id: string) => {
    selectedCharacters.value = selectedCharacters.value.filter(item => item.id !== id)
  }

  const clearSelectedCharacters = () => {
    selectedCharacters.value = []
    selectedCharacterId.value = null
    selectedCharacterName.value = null
    selectedCharacterContext.value = null
  }

  const setCharacterContext = (id: string, context: string | null) => {
    const target = selectedCharacters.value.find(item => item.id === id)
    if (target) {
      target.context = context
    }
    if (selectedCharacterId.value === id) {
      selectedCharacterContext.value = context
    }
  }

  return {
    outlineResult,
    chapterResult,
    polishResult,
    worldbuildResult,
    brainstormResult,
    evalResult,
    payloadPreview,
    loading,
    error,
    lastError,
    isLoading,
    currentAction,
    selectedCharacterId,
    selectedCharacterName,
    selectedCharacterContext,
    selectedCharacters,
    generationSettings,
    generationPresets,
    activeGenerationPreset,
    generateOutline,
    runGenerateOutline,
    generateChapter,
    runGenerateChapter,
    fetchDebugPayload,
    polishText,
    worldbuild,
    brainstorm,
    evalText,
    setSelectedCharacter,
    setSelectedCharacterContext,
    addSelectedCharacter,
    removeSelectedCharacter,
    clearSelectedCharacters,
    setCharacterContext,
    setGenerationPreset,
    updateGenerationSetting,
    getGenerationSettingsPayload,
  }
})
