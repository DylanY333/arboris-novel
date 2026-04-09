import { describe, expect, it } from 'vitest'
import router from '@/router'

describe('inspiration route entry', () => {
  it('uses /inspiration as canonical route', () => {
    const resolved = router.resolve('/inspiration')
    expect(resolved.name).toBe('InspirationMode')
    expect(resolved.path).toBe('/inspiration')
    expect(resolved.meta.title).toBe('灵感模式')
  })

  it('keeps /inspiration/capture as explicit secondary route', () => {
    const resolved = router.resolve('/inspiration/capture')
    expect(resolved.name).toBe('InspirationCapture')
    expect(resolved.path).toBe('/inspiration/capture')
    expect(String(resolved.meta.title)).toContain('进阶')
  })
})
