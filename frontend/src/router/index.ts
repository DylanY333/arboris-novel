import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    // 主入口 / 儀表板
    {
      path: '/',
      name: 'Dashboard',
      component: () => import('@/views/MainDashboardView.vue'),
      meta: { requiresAuth: true, title: '主控制台' },
    },
    {
      path: '/dashboard',
      redirect: { name: 'Dashboard' },
    },
    // Chat / 靈感
    {
      path: '/chat-assistant',
      name: 'ChatAssistant',
      component: () => import('@/views/ChatAssistant.vue'),
      meta: { requiresAuth: true, title: 'Chat 助手' },
    },
    {
      path: '/inspiration/capture',
      name: 'InspirationCapture',
      component: () => import('@/views/InspirationCaptureView.vue'),
      meta: { requiresAuth: true, title: '灵感捕捉' },
    },
    {
      path: '/highlights',
      name: 'HighlightLibrary',
      component: () => import('@/views/HighlightLibraryView.vue'),
      meta: { requiresAuth: true, title: '高光库' },
    },
    // 小說工作區 / 寫作
    {
      path: '/workspace',
      name: 'NovelWorkspace',
      component: () => import('@/views/NovelWorkspace.vue'),
      meta: { requiresAuth: true, title: '小说工作台' },
    },
    {
      path: '/novel/:id',
      name: 'NovelDetail',
      component: () => import('@/views/NovelDetail.vue'),
      props: true,
      meta: { requiresAuth: true, title: '小说详情' },
    },
    {
      path: '/writing-desk',
      name: 'WritingDesk',
      component: () => import('@/views/WritingDesk.vue'),
      meta: { requiresAuth: true, title: '写作桌面' },
    },
    {
      path: '/chapter-lab',
      name: 'ChapterLabCore',
      component: () => import('@/views/ChapterLabCoreView.vue'),
      meta: { requiresAuth: true, title: 'Chapter Lab' },
    },
    {
      path: '/chapter-lab/prompt-control',
      name: 'PromptControlPanel',
      component: () => import('@/views/PromptControlPanelView.vue'),
      meta: { requiresAuth: true, title: 'Prompt Control Panel' },
    },
    {
      path: '/chapter-lab/experiments',
      name: 'AutoExperimentEngine',
      component: () => import('@/views/AutoExperimentEngineView.vue'),
      meta: { requiresAuth: true, title: 'Auto Experiment Engine' },
    },
    {
      path: '/chapter-lab/ranking',
      name: 'RankingSelectionEngine',
      component: () => import('@/views/RankingSelectionEngineView.vue'),
      meta: { requiresAuth: true, title: 'Ranking & Selection Engine' },
    },
    {
      path: '/chapter-lab/feedback-loop',
      name: 'FeedbackLoopIntegration',
      component: () => import('@/views/FeedbackLoopIntegrationView.vue'),
      meta: { requiresAuth: true, title: 'Feedback Loop Integration' },
    },
    {
      path: '/chapter-lab/revenue-hooks',
      name: 'RevenueHookEngine',
      component: () => import('@/views/RevenueHookEngineView.vue'),
      meta: { requiresAuth: true, title: 'Revenue Hook Engine' },
    },
    {
      path: '/chapter-lab/retention-curves',
      name: 'RetentionCurveEngine',
      component: () => import('@/views/RetentionCurveEngineView.vue'),
      meta: { requiresAuth: true, title: 'Retention Curve Engine' },
    },
    {
      path: '/chapter-lab/pricing-strategy',
      name: 'PricingStrategyEngine',
      component: () => import('@/views/PricingStrategyEngineView.vue'),
      meta: { requiresAuth: true, title: 'Pricing Strategy Engine' },
    },
    {
      path: '/chapter-lab/conversion-optimizer',
      name: 'ConversionOptimizer',
      component: () => import('@/views/ConversionOptimizerView.vue'),
      meta: { requiresAuth: true, title: 'Conversion Optimizer' },
    },
    {
      path: '/chapter-lab/revenue-feedback',
      name: 'RevenueFeedbackLoop',
      component: () => import('@/views/RevenueFeedbackLoopView.vue'),
      meta: { requiresAuth: true, title: 'Revenue Feedback Loop' },
    },
    {
      path: '/detail/:id',
      redirect: to => ({ name: 'NovelDetail', params: to.params }),
    },
    // 資源 / 素材 / 導入
    {
      path: '/library',
      name: 'ResourceLibrary',
      component: () => import('@/views/ResourceLibrary.vue'),
      meta: { requiresAuth: true, title: '资源库' },
    },
    {
      path: '/import',
      name: 'NovelImport',
      component: () => import('@/views/NovelImport.vue'),
      meta: { requiresAuth: true, title: '小说导入' },
    },
    {
      path: '/materials',
      name: 'MaterialLibrary',
      component: () => import('@/views/MaterialLibrary.vue'),
      meta: { requiresAuth: true, title: '素材库' },
    },
    // 批次 / 規劃 / Token / Model
    {
      path: '/batch-jobs',
      name: 'BatchJobs',
      component: () => import('@/views/BatchJobs.vue'),
      meta: { requiresAuth: true, title: '批次任务' },
    },
    {
      path: '/resource-planner',
      name: 'ResourcePlanner',
      component: () => import('@/views/ResourcePlanner.vue'),
      meta: { requiresAuth: true, title: '资源规划' },
    },
    {
      path: '/token-dashboard',
      name: 'TokenDashboard',
      component: () => import('@/views/TokenDashboard.vue'),
      meta: { requiresAuth: true, title: 'Token 仪表盘' },
    },
    {
      path: '/council',
      name: 'ModelCouncil',
      component: () => import('@/views/CouncilPanel.vue'),
      meta: { requiresAuth: true, title: 'Model Council' },
    },
    // 劇情圖 / 關係圖
    {
      path: '/dramatic-graph',
      name: 'DramaticGraph',
      component: () => import('@/views/DramaticGraphView.vue'),
      meta: { requiresAuth: true, title: 'Dramatic Graph' },
    },
    {
      path: '/relations',
      name: 'RelationshipGraph',
      component: () => import('@/views/RelationshipGraphView.vue'),
      meta: { requiresAuth: true, title: '人物关系图' },
    },
    {
      path: '/plot-graph',
      name: 'PlotGraph',
      component: () => import('@/views/PlotStructureView.vue'),
      meta: { requiresAuth: true, title: 'Plot Graph' },
    },
    // Prompt / Worldbook / 知識 / RAG
    {
      path: '/prompt-library',
      name: 'PromptLibrary',
      component: () => import('@/views/PromptLibraryView.vue'),
      meta: { requiresAuth: true, title: '提示词管理' },
    },
    {
      path: '/characters',
      name: 'CharacterCenter',
      component: () => import('@/views/characters/CharacterCenterView.vue'),
      meta: { requiresAuth: true, title: '角色中心' },
    },
    {
      path: '/characters/analyze',
      name: 'CharacterAnalyzer',
      component: () => import('@/views/characters/CharacterAnalyzerView.vue'),
      meta: { requiresAuth: true, title: '角色 CITAF 分析' },
    },
    {
      path: '/worldbook',
      name: 'WorldbookManager',
      component: () => import('@/views/WorldbookManagerView.vue'),
      meta: { requiresAuth: true, title: '世界书管理' },
    },
    {
      path: '/knowledge-inbox',
      name: 'KnowledgeInbox',
      component: () => import('@/views/KnowledgeInboxView.vue'),
      meta: { requiresAuth: true, title: '知识 Inbox' },
    },
    {
      path: '/rag-debug',
      name: 'RAGDebug',
      component: () => import('@/views/RAGDebugView.vue'),
      meta: { requiresAuth: true, title: 'RAG Debug' },
    },
    {
      path: '/rag/debug',
      name: 'RAGDebugAlt',
      component: () => import('@/views/RAGDebugView.vue'),
      meta: { requiresAuth: true, title: 'RAG Debug' },
    },
    {
      path: '/rag/author',
      name: 'AuthorRagOrchestrator',
      component: () => import('@/views/rag/AuthorRagOrchestrator.vue'),
      meta: { requiresAuth: true, title: 'Author RAG Orchestrator' },
    },
    {
      path: '/rag/debug/v3',
      name: 'RAGDebugPanelV3',
      component: () => import('@/views/rag/RAGDebugPanelV3.vue'),
      meta: { requiresAuth: true, title: 'RAG Debug v3' },
    },
    {
      path: '/rag/ingest',
      name: 'RAGIngestion',
      component: () => import('@/views/RAGIngestionView.vue'),
      meta: { requiresAuth: true, title: 'RAG Ingestion' },
    },
    // Story Engine
    {
      path: '/story-engine',
      name: 'StoryEngine',
      component: () => import('@/views/StoryEngineView.vue'),
      meta: { requiresAuth: true, title: 'Story Engine' },
    },
    {
      path: '/story/context-inspector',
      name: 'StoryContextInspector',
      component: () => import('@/views/story/ContextInspectorView.vue'),
      meta: { requiresAuth: true, title: 'Context Inspector' },
    },
    // 其他已存在功能
    {
      path: '/rewrite-assistant',
      name: 'RewriteAssistant',
      component: () => import('@/views/RewriteAssistantView.vue'),
      meta: { requiresAuth: true, title: '改写助手' },
    },
    {
      path: '/writing-report',
      name: 'WritingReport',
      component: () => import('@/views/WritingReportView.vue'),
      meta: { requiresAuth: true, title: '写作报告' },
    },
    {
      path: '/voice-panel',
      name: 'VoicePanel',
      component: () => import('@/views/VoiceCommandPanel.vue'),
      meta: { requiresAuth: true, title: '语音面板' },
    },
    // 認證 / 管理
    {
      path: '/login',
      name: 'Login',
      component: () => import('@/views/Login.vue'),
      meta: { title: '登录' },
    },
    {
      path: '/register',
      name: 'Register',
      component: () => import('@/views/Register.vue'),
      meta: { title: '注册' },
    },
    {
      path: '/admin',
      name: 'Admin',
      component: () => import('@/views/AdminView.vue'),
      meta: { requiresAuth: true, requiresAdmin: true, title: '管理后台' },
    },
    {
      path: '/admin/novel/:id',
      name: 'AdminNovelDetail',
      component: () => import('@/views/AdminNovelDetail.vue'),
      props: true,
      meta: { requiresAuth: true, requiresAdmin: true, title: '小说管理' },
    },
    // 設定
    {
      path: '/settings',
      name: 'Settings',
      component: () => import('@/views/SettingsView.vue'),
      meta: { requiresAuth: true, title: '系统设置' },
    },
    // 404
    {
      path: '/:pathMatch(.*)*',
      name: 'NotFound',
      component: () => import('@/views/NotFoundView.vue'),
      meta: { title: '页面不存在' },
    },
  ] as RouteRecordRaw[],
})

router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()
  const disableAuthEnv = import.meta.env.VITE_DISABLE_AUTH === 'true'

  // 如果環境直接要求禁用認證，立即啟用匿名模式並跳過登入頁
  if (disableAuthEnv) {
    authStore.enableAnonymous()
    if (to.path === '/login') {
      next('/')
      return
    }
  }

  // 預先拉取後端開關
  if (!authStore.authOptionsLoaded) {
    await authStore.fetchAuthOptions().catch(() => undefined)
  }
  if (disableAuthEnv || authStore.isAuthDisabled) {
    authStore.enableAnonymous()
    if (to.path === '/login') {
      next('/')
      return
    }
  }
  
  // Attempt to fetch user info if token exists but user info is not loaded
  if (authStore.token && !authStore.user) {
    await authStore.fetchUser()
  }

  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)
  const requiresAdmin = to.matched.some(record => record.meta.requiresAdmin)
  const isAuthenticated = authStore.isAuthenticated
  const isAdmin = authStore.user?.is_admin

  const mustChangePassword = authStore.user?.is_admin && authStore.mustChangePassword

  if (requiresAuth && !isAuthenticated) {
    next('/login')
  } else if (requiresAdmin && !isAdmin) {
    next('/') // Redirect to a non-admin page if not an admin
  } else if (isAuthenticated && mustChangePassword) {
    if (to.name !== 'admin' || to.query.tab !== 'password') {
      next({ name: 'admin', query: { tab: 'password' } })
    } else {
      next()
    }
  }
  else {
    next()
  }
})

export default router
