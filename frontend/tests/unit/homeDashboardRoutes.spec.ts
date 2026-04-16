import { describe, expect, it } from 'vitest'
import router from '@/router'

describe('home and dashboard route ownership', () => {
  it('keeps Home on / and Dashboard on /dashboard', () => {
    const home = router.getRoutes().find(route => route.path === '/')
    const dashboard = router.getRoutes().find(route => route.path === '/dashboard')

    expect(home?.name).toBe('Home')
    expect(String(home?.meta.title)).toContain('创作中心')
    expect(dashboard?.name).toBe('Dashboard')
    expect(dashboard?.redirect).toBeUndefined()
    expect(String(dashboard?.meta.title)).toContain('主控制台')
  })

  it('redirects legacy RAG debug routes to the v3 surface', () => {
    const legacy = router.getRoutes().find(route => route.path === '/rag-debug')
    const legacyAlt = router.getRoutes().find(route => route.path === '/rag/debug')

    expect(legacy?.redirect).toEqual({ name: 'RAGDebugPanelV3' })
    expect(legacyAlt?.redirect).toEqual({ name: 'RAGDebugPanelV3' })
  })
})
