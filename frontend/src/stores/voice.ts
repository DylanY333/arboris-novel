import { defineStore } from 'pinia'
import { ref } from 'vue'
import { voiceAPI, type VoiceIntent, type VoiceIntentRequest } from '@/api/voice'

export const useVoiceStore = defineStore('voice', () => {
  const lastTranscript = ref<string | null>(null)
  const lastIntent = ref<VoiceIntent | null>(null)
  const listeningState = ref<'idle' | 'listening'>('idle')
  const error = ref<string | null>(null)

  async function sendTranscript(payload: VoiceIntentRequest) {
    error.value = null
    lastTranscript.value = payload.transcript
    const intent = await voiceAPI.parseIntent(payload)
    lastIntent.value = intent
    return intent
  }

  async function executeIntent(intent: VoiceIntent) {
    // 最小閉環：僅回傳 intent，後續可串寫作操作
    lastIntent.value = intent
  }

  function toggleListening() {
    listeningState.value = listeningState.value === 'listening' ? 'idle' : 'listening'
  }

  return {
    lastTranscript,
    lastIntent,
    listeningState,
    error,
    sendTranscript,
    executeIntent,
    toggleListening,
  }
})
