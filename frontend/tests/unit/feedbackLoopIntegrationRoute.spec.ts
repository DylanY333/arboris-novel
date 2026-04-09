import router from '@/router'

describe('feedback loop integration route', () => {
  it('registers /chapter-lab/feedback-loop as an authenticated route', () => {
    const route = router.getRoutes().find(entry => entry.name === 'FeedbackLoopIntegration')

    expect(route?.path).toBe('/chapter-lab/feedback-loop')
    expect(route?.meta.requiresAuth).toBe(true)
    expect(route?.meta.title).toBe('Feedback Loop Integration')
  })
})
