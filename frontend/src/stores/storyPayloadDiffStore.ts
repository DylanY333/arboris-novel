import { defineStore } from 'pinia'

type PayloadSource = 'inspector' | 'manual'

interface PayloadDiffState {
  leftSource: PayloadSource
  rightSource: PayloadSource
  leftRaw: string | null
  rightRaw: string | null
  leftPayload: unknown | null
  rightPayload: unknown | null
  leftParseError: string | null
  rightParseError: string | null
  isSyncingFromInspector: boolean
}

export const useStoryPayloadDiffStore = defineStore('storyPayloadDiff', {
  state: (): PayloadDiffState => ({
    leftSource: 'manual',
    rightSource: 'manual',
    leftRaw: null,
    rightRaw: null,
    leftPayload: null,
    rightPayload: null,
    leftParseError: null,
    rightParseError: null,
    isSyncingFromInspector: false,
  }),
  getters: {
    leftParsed: state => {
      if (!state.leftRaw) return null
      try {
        return JSON.parse(state.leftRaw) as any
      } catch (err) {
        return null
      }
    },
    rightParsed: state => {
      if (!state.rightRaw) return null
      try {
        return JSON.parse(state.rightRaw) as any
      } catch (err) {
        return null
      }
    },
    hasDiff: state => (state.leftRaw ?? '') !== (state.rightRaw ?? ''),
  },
  actions: {
    setLeftFromInspector(payload: unknown) {
      this.isSyncingFromInspector = true
      try {
        this.leftPayload = payload ?? null
        this.leftRaw = payload ? JSON.stringify(payload, null, 2) : null
        this.leftSource = 'inspector'
        this.leftParseError = null
      } catch (err) {
        this.leftRaw = null
        this.leftParseError = err instanceof Error ? err.message : '無法從 inspector 解析 payload'
      } finally {
        this.isSyncingFromInspector = false
      }
    },
    setRightFromInspector(payload: unknown) {
      this.isSyncingFromInspector = true
      try {
        this.rightPayload = payload ?? null
        this.rightRaw = payload ? JSON.stringify(payload, null, 2) : null
        this.rightSource = 'inspector'
        this.rightParseError = null
      } catch (err) {
        this.rightRaw = null
        this.rightParseError = err instanceof Error ? err.message : '無法從 inspector 解析 payload'
      } finally {
        this.isSyncingFromInspector = false
      }
    },
    setLeftRaw(json: string) {
      this.leftSource = 'manual'
      this.leftRaw = json
      try {
        this.leftPayload = json ? JSON.parse(json) : null
        this.leftParseError = null
      } catch (err) {
        this.leftPayload = null
        this.leftParseError = err instanceof Error ? err.message : 'JSON 解析失敗'
      }
    },
    setRightRaw(json: string) {
      this.rightSource = 'manual'
      this.rightRaw = json
      try {
        this.rightPayload = json ? JSON.parse(json) : null
        this.rightParseError = null
      } catch (err) {
        this.rightPayload = null
        this.rightParseError = err instanceof Error ? err.message : 'JSON 解析失敗'
      }
    },
    resetDiff() {
      this.leftSource = 'manual'
      this.rightSource = 'manual'
      this.leftRaw = null
      this.rightRaw = null
      this.leftPayload = null
      this.rightPayload = null
      this.leftParseError = null
      this.rightParseError = null
      this.isSyncingFromInspector = false
    },
  },
})
