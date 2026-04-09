import { describe, expect, it } from 'vitest'

import router from '@/router'

describe('PromptControlPanel route', () => {
  it('registers /chapter-lab/prompt-control as an authenticated route', () => {
    const route = router.getRoutes().find(row => row.name === 'PromptControlPanel')

    expect(route?.path).toBe('/chapter-lab/prompt-control')
    expect(route?.meta?.requiresAuth).toBe(true)
    expect(route?.meta?.title).toBe('Prompt Control Panel')
  })
})
