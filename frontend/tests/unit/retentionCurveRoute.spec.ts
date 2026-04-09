import { describe, expect, it, vi } from 'vitest'

vi.mock('@/stores/auth', () => ({
  useAuthStore: () => ({
    authOptionsLoaded: true,
    isAuthDisabled: false,
    token: null,
    user: { is_admin: false },
    mustChangePassword: false,
    isAuthenticated: true,
    enableAnonymous: vi.fn(),
    fetchAuthOptions: vi.fn(),
    fetchUser: vi.fn(),
  }),
}))

import router from '@/router'

describe('RetentionCurveEngine route', () => {
  it('registers the Retention Curve Engine policy surface under chapter lab', () => {
    const route = router.getRoutes().find(candidate => candidate.name === 'RetentionCurveEngine')

    expect(route).toBeDefined()
    expect(route?.path).toBe('/chapter-lab/retention-curves')
    expect(route?.meta.title).toBe('Retention Curve Engine')
  })
})
