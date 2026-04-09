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

describe('ConversionOptimizer route', () => {
  it('registers the Conversion Optimizer policy surface under chapter lab', () => {
    const route = router.getRoutes().find(candidate => candidate.name === 'ConversionOptimizer')

    expect(route).toBeDefined()
    expect(route?.path).toBe('/chapter-lab/conversion-optimizer')
    expect(route?.meta.title).toBe('Conversion Optimizer')
  })
})
