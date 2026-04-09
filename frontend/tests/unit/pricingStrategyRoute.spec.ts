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

describe('PricingStrategyEngine route', () => {
  it('registers the Pricing Strategy Engine policy surface under chapter lab', () => {
    const route = router.getRoutes().find(candidate => candidate.name === 'PricingStrategyEngine')

    expect(route).toBeDefined()
    expect(route?.path).toBe('/chapter-lab/pricing-strategy')
    expect(route?.meta.title).toBe('Pricing Strategy Engine')
  })
})
