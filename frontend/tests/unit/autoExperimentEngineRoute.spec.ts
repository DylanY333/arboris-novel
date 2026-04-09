import { describe, expect, it } from 'vitest'

import router from '@/router'

describe('AutoExperimentEngine route', () => {
  it('registers /chapter-lab/experiments as an authenticated route', () => {
    const route = router.getRoutes().find(row => row.name === 'AutoExperimentEngine')

    expect(route?.path).toBe('/chapter-lab/experiments')
    expect(route?.meta?.requiresAuth).toBe(true)
    expect(route?.meta?.title).toBe('Auto Experiment Engine')
  })
})
