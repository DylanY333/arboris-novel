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

describe('RevenueFeedbackLoop route', () => {
  it('registers the Revenue Feedback Loop policy surface under chapter lab', () => {
    const route = router.getRoutes().find(candidate => candidate.name === 'RevenueFeedbackLoop')

    expect(route).toBeDefined()
    expect(route?.path).toBe('/chapter-lab/revenue-feedback')
    expect(route?.meta.title).toBe('Revenue Feedback Loop')
  })
})
