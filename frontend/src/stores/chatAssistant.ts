import { defineStore } from 'pinia'
import { ref, watch } from 'vue'
import { ChatAssistantAPI, type ChatAssistantPayload, type ChatAssistantResult } from '@/api/chatAssistant'

export type ChatAssistantHistoryEntry = ChatAssistantResult & {
  timestamp: string
  isError?: boolean
}

const HISTORY_KEY = 'chatAssistant:history:v1'
const SETTINGS_KEY = 'chatAssistant:settings:v1'
const HISTORY_LIMIT = 30
const isBrowser = typeof window !== 'undefined'

function loadHistory(): ChatAssistantHistoryEntry[] {
  if (!isBrowser) return []
  try {
    const raw = window.localStorage.getItem(HISTORY_KEY)
    if (raw) {
      const parsed = JSON.parse(raw)
      if (Array.isArray(parsed)) {
        return parsed
      }
    }
  } catch {
    // ignore corrupted cache
  }
  return []
}

function loadSettings(): { persistHistory: boolean } {
  if (!isBrowser) return { persistHistory: true }
  try {
    const raw = window.localStorage.getItem(SETTINGS_KEY)
    if (raw) {
      const parsed = JSON.parse(raw)
      return {
        persistHistory: typeof parsed.persistHistory === 'boolean' ? parsed.persistHistory : true,
      }
    }
  } catch {
    // ignore
  }
  return { persistHistory: true }
}

export const useChatAssistantStore = defineStore('chatAssistant', () => {
  const history = ref<ChatAssistantHistoryEntry[]>(loadHistory())
  const loading = ref(false)
  const error = ref<string | null>(null)
  const { persistHistory: initialPersist } = loadSettings()
  const persistHistory = ref(initialPersist)

  async function execute(payload: ChatAssistantPayload) {
    loading.value = true
    error.value = null
    try {
      const result = await ChatAssistantAPI.execute(payload)
      const entry: ChatAssistantHistoryEntry = {
        ...result,
        timestamp: new Date().toISOString(),
      }
      history.value.unshift(entry)
      trimHistory()
      maybePersistHistory()
      return entry
    } catch (err) {
      const message = err instanceof Error ? err.message : '指令執行失敗'
      error.value = message
      const entry: ChatAssistantHistoryEntry = {
        intent: 'error',
        summary: message,
        payload: { context: payload },
        timestamp: new Date().toISOString(),
        isError: true,
      }
      history.value.unshift(entry)
      trimHistory()
      maybePersistHistory()
      throw err
    } finally {
      loading.value = false
    }
  }

  function clearHistory() {
    history.value = []
    if (isBrowser) {
      window.localStorage.removeItem(HISTORY_KEY)
    }
  }

  function trimHistory() {
    if (history.value.length > HISTORY_LIMIT) {
      history.value.splice(HISTORY_LIMIT)
    }
  }

  function maybePersistHistory() {
    if (!persistHistory.value || !isBrowser) return
    try {
      window.localStorage.setItem(HISTORY_KEY, JSON.stringify(history.value))
    } catch {
      // ignore storage errors
    }
  }

  watch(
    () => persistHistory.value,
    (value) => {
      if (!isBrowser) return
      try {
        window.localStorage.setItem(SETTINGS_KEY, JSON.stringify({ persistHistory: value }))
      } catch {
        // ignore
      }
      if (!value) {
        window.localStorage.removeItem(HISTORY_KEY)
      } else {
        maybePersistHistory()
      }
    },
  )

  return {
    history,
    loading,
    error,
    persistHistory,
    execute,
    clearHistory,
  }
})
