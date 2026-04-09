<template>
  <div class="flex items-center justify-center min-h-screen p-4 relative">
    <!-- Modal -->
    <div v-if="showModal" class="fixed inset-0 bg-slate-900/60 z-50 flex items-center justify-center p-4 backdrop-blur-sm" @click.self="closeModal">
      <div class="w-full max-w-4xl bg-white rounded-2xl shadow-xl overflow-hidden transform transition-all duration-300 flex flex-col max-h-[90vh]">
        <div class="p-8 sm:p-10 pb-4">
            <!-- 头部标题 -->
            <header class="text-center mb-6">
                <h1 class="text-2xl sm:text-3xl font-bold text-slate-800">更新日志</h1>
            </header>
            
            <!-- 加入交流群部分 (动态) -->
            <div v-if="communityLog" class="bg-slate-50 border border-slate-200 rounded-xl p-4">
                <div v-html="renderMarkdown(communityLog.content)"></div>
            </div>
        </div>
        <div class="px-8 sm:px-10 pb-8 sm:pb-10 overflow-y-auto flex-1">
            <!-- 日志条目列表 - 时间线样式 -->
            <div class="flow-root">
                <ul role="list" class="-mb-8">
                    
                    <!-- Timeline Item -->
                    <li v-for="(log, index) in filteredUpdateLogs" :key="log.id">
                        <div class="relative pb-8">
                            <!-- 连接线 (除了最后一个) -->
                            <span v-if="index < filteredUpdateLogs.length - 1" class="absolute left-2.5 top-4 -ml-px h-full w-0.5 bg-slate-200" aria-hidden="true"></span>
                            <div class="relative flex items-start space-x-4">
                                <!-- 时间线上的圆点 -->
                                <div class="h-5 w-5 bg-blue-500 rounded-full flex items-center justify-center ring-8 ring-white mt-1"></div>
                                <!-- 卡片内容 -->
                                <div class="min-w-0 flex-1">
                                    <div class="bg-slate-50/80 border border-slate-200/80 rounded-xl p-4">
                                        <time class="text-sm font-semibold text-slate-600">{{ new Date(log.created_at).toLocaleDateString() }}</time>
                                        <div class="mt-3 prose max-w-none prose-sm prose-slate" v-html="renderMarkdown(log.content)"></div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </li>
                </ul>
            </div>
        </div>
        
        <!-- 底部操作按钮 -->
        <footer class="bg-slate-50/70 px-8 py-4 border-t border-slate-200 mt-auto">
            <div class="flex justify-end items-center space-x-4">
                <button @click="hideModalToday" class="px-5 py-2 text-sm font-semibold text-slate-600 bg-transparent rounded-lg hover:bg-slate-200 transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-slate-400">
                    今日不再显示
                </button>
                <button @click="closeModal" class="px-5 py-2 text-sm font-semibold text-white bg-blue-600 rounded-lg hover:bg-blue-700 transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-blue-500 shadow-sm">
                    关闭
                </button>
            </div>
        </footer>
      </div>
    </div>
    <div class="absolute top-4 right-4 flex space-x-2">
        <router-link
          to="/settings"
          class="px-4 py-2 text-gray-600 hover:text-gray-800 hover:bg-gray-100 rounded-lg transition-colors flex items-center gap-2 cursor-pointer"
        >
          设置
        </router-link>
        <button
          @click="handleLogout"
          class="px-4 py-2 text-gray-600 hover:text-gray-800 hover:bg-gray-100 rounded-lg transition-colors flex items-center gap-2 cursor-pointer"
        >
          退出登录
        </button>
    </div>
    <div class="w-full max-w-4xl mx-auto">
      <div class="text-center p-8 fade-in">
        <h1 class="text-4xl md:text-5xl font-bold text-gray-800 mb-4">拯救小说家：创作中心</h1>
        <p class="text-lg text-gray-600 mb-6">从一个新灵感开始，或继续打磨你的世界。</p>

        <div class="max-w-4xl mx-auto mb-10">
          <div class="bg-white/80 backdrop-blur-xl border border-slate-100 rounded-2xl shadow flex flex-col md:flex-row md:items-center md:justify-between gap-4 p-6 text-left">
            <div>
              <p class="text-sm uppercase tracking-widest text-slate-400">快速指令 · Chat Assistant</p>
              <h2 class="text-xl font-semibold text-slate-900 mt-1">透過自然語言驅動管理任務</h2>
              <p class="text-sm text-slate-600 mt-2">
                查詢 Token 成本、拉取評估摘要、生成資源計畫或追蹤批次任務，離開工作台也能即時掌握。
              </p>
              <div class="flex flex-wrap gap-2 mt-3">
                <button
                  v-for="useCase in assistantUseCases"
                  :key="useCase.label"
                  class="px-3 py-1.5 text-xs rounded-full bg-slate-100 text-slate-600 hover:bg-slate-200"
                  @click.stop="openChatAssistantTip(useCase.message)"
                >
                  {{ useCase.label }}
                </button>
              </div>
            </div>
            <router-link
              to="/chat-assistant"
              class="inline-flex items-center justify-center px-5 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold shadow hover:bg-indigo-700 transition whitespace-nowrap"
            >
              開啟 Chat Assistant →
            </router-link>
          </div>
        </div>

        <div class="grid md:grid-cols-2 gap-8 max-w-4xl mx-auto">
          <!-- 灵感模式卡片 -->
          <div
            @click="goToInspiration"
            class="group p-8 bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 cursor-pointer"
          >
            <h2 class="text-2xl font-bold text-indigo-600 mb-3">灵感模式</h2>
            <p class="text-gray-600">没有头绪？让AI通过对话式引导，帮你构建故事的雏形。</p>
          </div>

          <!-- 小说工作台卡片 -->
          <div
            @click="goToWorkspace"
            class="group p-8 bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 cursor-pointer"
          >
            <h2 class="text-2xl font-bold text-teal-600 mb-3">小说工作台</h2>
            <p class="text-gray-600">查看、编辑和管理你所有的小说项目工程。</p>
          </div>

          <!-- 资源库卡片 -->
          <div
            @click="goToResourceLibrary"
            class="group p-8 bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 cursor-pointer"
          >
            <h2 class="text-2xl font-bold text-amber-600 mb-3">资源库</h2>
            <p class="text-gray-600">集中管理角色、世界观等设定，快速复用到不同项目。</p>
          </div>

          <!-- 小说导入卡片 -->
          <div
            @click="goToNovelImport"
            class="group p-8 bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 cursor-pointer"
          >
            <h2 class="text-2xl font-bold text-indigo-600 mb-3">小说导入</h2>
            <p class="text-gray-600">上传现有文本并让 AI 拆解角色与世界观，快速建立设定。</p>
          </div>

          <!-- 素材庫卡片 -->
          <div
            @click="goToMaterialLibrary"
            class="group p-8 bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 cursor-pointer"
          >
            <h2 class="text-2xl font-bold text-emerald-600 mb-3">素材库</h2>
            <p class="text-gray-600">整理武器、术法、历史与写作素材，供 AI 与项目随时引用。</p>
          </div>

          <!-- 批次任務 -->
          <div
            @click="goToBatchJobs"
            class="group p-8 bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 cursor-pointer"
          >
            <h2 class="text-2xl font-bold text-purple-600 mb-3">批次任务</h2>
            <p class="text-gray-600">選擇資料夾，自動排程逐檔匯入小說或素材。</p>
          </div>
          <div
            @click="goToResourcePlanner"
            class="group p-8 bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 cursor-pointer"
          >
            <h2 class="text-2xl font-bold text-pink-600 mb-3">Resource Planner</h2>
            <p class="text-gray-600">一鍵生成 cast/場景/規則/證據，保障章節生成不丟球。</p>
          </div>
          <div
            @click="goToTokenDashboard"
            class="group p-8 bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 cursor-pointer"
          >
            <h2 class="text-2xl font-bold text-sky-600 mb-3">Token Dashboard</h2>
            <p class="text-gray-600">監控 Token 預算、估算下個章節成本並自動記帳。</p>
          </div>
          <div
            @click="goToChatAssistant"
            class="group p-8 bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 cursor-pointer"
          >
            <h2 class="text-2xl font-bold text-red-500 mb-3">Chat Assistant</h2>
            <p class="text-gray-600">用自然語言查成本、看評估、產生資源計畫或掌握批次任務。</p>
          </div>
          <div
            @click="goToCouncilPanel"
            class="group p-8 bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 cursor-pointer"
          >
            <h2 class="text-2xl font-bold text-indigo-600 mb-3">Model Council</h2>
            <p class="text-gray-600">估算成本、啟動審議並管理三模型委員會紀錄。</p>
          </div>
          <div
            @click="goToRelations"
            class="group p-8 bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 cursor-pointer"
          >
            <h2 class="text-2xl font-bold text-amber-600 mb-3">Dramatic Graph</h2>
            <p class="text-gray-600">查看角色關係隨章節的變化，快速檢查衝突/情感強度。</p>
          </div>
          <div
            @click="goToPlotGraph"
            class="group p-8 bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 cursor-pointer"
          >
            <h2 class="text-2xl font-bold text-sky-700 mb-3">Plot Graph</h2>
            <p class="text-gray-600">瀏覽事件因果、故事線映射與節奏標籤，確保劇情不脫軌。</p>
          </div>
          <div
            @click="goToPromptManagement"
            class="group p-8 bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg hover:shadow-2xl transition-all duration-300 transform hover:-translate-y-2 cursor-pointer"
          >
            <h2 class="text-2xl font-bold text-slate-800 mb-3">提示詞管理</h2>
            <p class="text-gray-600">查看/編輯各流程提示詞，套用預設，標示 MBTI 與角色庫引用。</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { marked } from 'marked'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { getLatestUpdates } from '../api/updates'
import type { UpdateLog } from '../api/updates'

marked.setOptions({
  gfm: true,           // 启用 GitHub 风格语法（表格/任务列表/自动链接 等）
  breaks: true         // 将单个换行视为 <br>（常见于后端返回的段落）
})

const renderMarkdown = (md: string) => marked.parse(md)

const router = useRouter()
const authStore = useAuthStore()

const showModal = ref(false)
const updateLogs = ref<UpdateLog[]>([])
const assistantUseCases = [
  { label: '查詢 Token 成本', message: '查詢專案 token 成本' },
  { label: '評估摘要', message: '列出最近的評估摘要' },
  { label: '資源計畫', message: '為目前章節生成資源計畫' },
  { label: '批次狀態', message: '查看批次任務進度' }
]

// 查找包含“交流群”的日志
const communityLog = computed(() => {
  return updateLogs.value.find(log => /交流群/.test(log.content))
})

// 过滤掉包含“交流群”的日志，用于时间线显示
const filteredUpdateLogs = computed(() => {
  if (!communityLog.value) {
    return updateLogs.value
  }
  return updateLogs.value.filter(log => log.id !== communityLog.value!.id)
})

onMounted(async () => {
  const hideUntil = localStorage.getItem('hideAnnouncement')
  if (hideUntil !== new Date().toDateString()) {
    try {
      updateLogs.value = await getLatestUpdates()
      if (updateLogs.value.length > 0) {
        showModal.value = true
      }
    } catch (error) {
      console.error('Failed to fetch update logs:', error)
    }
  }
})

const closeModal = () => {
  showModal.value = false
}

const hideModalToday = () => {
  localStorage.setItem('hideAnnouncement', new Date().toDateString())
  closeModal()
}


const handleLogout = () => {
  authStore.logout()
  router.push('/login')
}

const goToInspiration = () => {
  router.push({ name: 'InspirationMode' })
}

const goToWorkspace = () => {
  router.push('/workspace')
}

const goToResourceLibrary = () => {
  router.push('/library')
}

const goToNovelImport = () => {
  router.push('/import')
}

const goToMaterialLibrary = () => {
  router.push('/materials')
}

const goToBatchJobs = () => {
  router.push('/batch-jobs')
}

const goToResourcePlanner = () => {
  router.push('/resource-planner')
}

const goToTokenDashboard = () => {
  router.push('/token-dashboard')
}

const goToChatAssistant = () => {
  router.push('/chat-assistant')
}

const goToCouncilPanel = () => {
  router.push('/council')
}

const goToRelations = () => {
  router.push('/relations')
}

const goToPlotGraph = () => {
  router.push('/plot-graph')
}

const goToPromptManagement = () => {
  router.push({ name: 'admin', query: { tab: 'prompts' } })
}

const openChatAssistantTip = (message?: string) => {
  router.push({
    name: 'chat-assistant',
    query: message ? { message } : undefined,
  })
}
</script>
