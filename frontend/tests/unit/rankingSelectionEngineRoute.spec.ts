import router from '@/router'

describe('ranking selection route', () => {
  it('registers /chapter-lab/ranking as an authenticated route', () => {
    const route = router.getRoutes().find(entry => entry.name === 'RankingSelectionEngine')

    expect(route?.path).toBe('/chapter-lab/ranking')
    expect(route?.meta.requiresAuth).toBe(true)
    expect(route?.meta.title).toBe('Ranking & Selection Engine')
  })
})
