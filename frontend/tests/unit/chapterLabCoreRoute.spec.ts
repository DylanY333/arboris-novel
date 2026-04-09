import { describe, expect, it } from 'vitest'

import router from '@/router'

describe('ChapterLabCore route', () => {
  it('registers /chapter-lab as an authenticated route', () => {
    const route = router.getRoutes().find(row => row.name === 'ChapterLabCore')

    expect(route?.path).toBe('/chapter-lab')
    expect(route?.meta?.requiresAuth).toBe(true)
    expect(route?.meta?.title).toBe('Chapter Lab')
  })
})
