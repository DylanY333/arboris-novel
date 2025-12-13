import { beforeEach, describe, expect, it } from 'vitest'
import { createPinia, setActivePinia } from 'pinia'
import { useStoryPayloadDiffStore } from '@/stores/storyPayloadDiffStore'

describe('useStoryPayloadDiffStore', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
  })

  it('初始化 state 正確', () => {
    const store = useStoryPayloadDiffStore()
    expect(store.leftSource).toBe('manual')
    expect(store.rightSource).toBe('manual')
    expect(store.leftRaw).toBeNull()
    expect(store.rightRaw).toBeNull()
    expect(store.leftPayload).toBeNull()
    expect(store.rightPayload).toBeNull()
    expect(store.leftParseError).toBeNull()
    expect(store.rightParseError).toBeNull()
    expect(store.isSyncingFromInspector).toBe(false)
    expect(store.hasDiff).toBe(false)
  })

  it('setLeftRaw / setRightRaw 解析合法與非法 JSON', () => {
    const store = useStoryPayloadDiffStore()
    store.setLeftRaw('{"foo":1}')
    store.setRightRaw('{"bar":2}')

    expect(store.leftPayload).toEqual({ foo: 1 })
    expect(store.rightPayload).toEqual({ bar: 2 })
    expect(store.leftParseError).toBeNull()
    expect(store.rightParseError).toBeNull()

    store.setLeftRaw('{ broken')
    store.setRightRaw('not json')

    expect(store.leftPayload).toBeNull()
    expect(store.rightPayload).toBeNull()
    expect(store.leftParseError).toBeTruthy()
    expect(store.rightParseError).toBeTruthy()
  })

  it('setLeftFromInspector / setRightFromInspector 會存入 prettified JSON 並設定來源', () => {
    const store = useStoryPayloadDiffStore()
    const payload = { foo: 'bar' }

    store.setLeftFromInspector(payload)
    expect(store.leftSource).toBe('inspector')
    expect(store.leftParseError).toBeNull()
    expect(store.leftRaw).toBe(JSON.stringify(payload, null, 2))

    store.setRightFromInspector(payload)
    expect(store.rightSource).toBe('inspector')
    expect(store.rightParseError).toBeNull()
    expect(store.rightRaw).toBe(JSON.stringify(payload, null, 2))
  })

  it('Inspector payload stringify 失敗時，會填入錯誤並重置 syncing 標記', () => {
    const store = useStoryPayloadDiffStore()
    const circular: any = {}
    circular.self = circular

    store.setLeftFromInspector(circular)

    expect(store.leftRaw).toBeNull()
    expect(store.leftParseError).toBeTruthy()
    expect(store.isSyncingFromInspector).toBe(false)
  })

  it('hasDiff getter 在左右不同時為 true', () => {
    const store = useStoryPayloadDiffStore()
    store.setLeftRaw('{"a":1}')
    store.setRightRaw('{"a":1}')
    expect(store.hasDiff).toBe(false)

    store.setRightRaw('{"a":2}')
    expect(store.hasDiff).toBe(true)
  })
})
