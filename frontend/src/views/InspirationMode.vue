<template>
  <div class="flex items-center justify-center min-h-screen p-4">
    <div class="w-full max-w-6xl mx-auto">
      <!-- 灵感模式入口界面 -->
      <div v-if="!conversationStarted" class="text-center p-8 bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg fade-in">
        <h1 class="text-4xl md:text-5xl font-bold text-gray-800">小说家的新篇章</h1>
        <p class="text-lg text-gray-600 mt-4 mb-8">
          准备好释放你的创造力了吗？让AI引导你，一步步构建出独一无二的故事世界。
        </p>
        <button
          @click="startConversation"
          :disabled="novelStore.isLoading"
          class="bg-indigo-500 text-white font-bold py-3 px-8 rounded-full hover:bg-indigo-600 transition-all duration-300 transform hover:scale-105 shadow-lg focus:outline-none focus:ring-4 focus:ring-indigo-300 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {{ novelStore.isLoading ? '正在准备...' : '开启灵感模式' }}
        </button>
        <p class="mt-4 text-sm text-slate-500">默认会先走对话引导；若只想快速贴原文，可使用进阶捕捉入口。</p>
        <button
          @click="goToCaptureEntry"
          class="mt-2 inline-flex items-center gap-1 text-sm text-indigo-600 hover:text-indigo-800 transition-colors"
        >
          进阶入口：直接文本捕捉 →
        </button>
        <button
          @click="goBack"
          class="mt-6 block mx-auto text-gray-500 hover:text-gray-800 transition-colors"
        >
          返回
        </button>
      </div>

      <!-- 灵感模式交互界面 -->
      <div
        v-else-if="!showBlueprintConfirmation && !showBlueprint"
        class="h-[90vh] max-h-[950px] flex flex-col bg-white rounded-2xl shadow-2xl overflow-hidden fade-in"
      >
        <!-- 头部 -->
        <div class="p-4 border-b border-gray-200">
          <div class="flex justify-between items-center">
            <div class="flex items-center gap-2">
              <span class="relative flex h-3 w-3">
                <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-indigo-400 opacity-75"></span>
                <span class="relative inline-flex rounded-full h-3 w-3 bg-indigo-500"></span>
              </span>
              <span class="text-sm font-medium text-indigo-600">与“文思”对话中...</span>
            </div>
            <div class="flex items-center gap-4">
              <div class="relative">
                <button
                  @click="showAdvancedControls = !showAdvancedControls"
                  class="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs font-medium text-slate-600 hover:bg-slate-100"
                >
                  草稿偏好
                  <span class="text-[10px] text-slate-400">可选</span>
                </button>
                <div
                  v-if="showAdvancedControls"
                  class="absolute right-0 top-9 z-20 w-72 rounded-xl border border-slate-200 bg-white p-3 shadow-xl space-y-2 text-xs text-slate-700"
                >
                  <label class="flex flex-col gap-1">
                    <span class="font-medium text-slate-500">Persona</span>
                    <select v-model="selectedPersona" class="border border-slate-200 rounded px-2 py-1 text-xs">
                      <option value="">（無）</option>
                      <option v-for="persona in personaOptions" :key="persona" :value="persona">{{ persona }}</option>
                    </select>
                  </label>
                  <label class="flex items-center gap-2">
                    <input type="checkbox" v-model="includeResources" />
                    引用資源庫
                  </label>
                  <label class="flex items-center gap-2">
                    <input type="checkbox" v-model="includeMaterials" />
                    引用素材庫
                  </label>
                  <p class="text-[11px] text-slate-400">不设置也可正常完成灵感对话。</p>
                </div>
              </div>
              <span v-if="currentTurn > 0" class="text-sm font-medium text-gray-500 bg-gray-100 px-2 py-1 rounded-md">
                第 {{ currentTurn }} 轮
              </span>
              <button
                @click="handleRestart"
                title="重新开始"
                class="text-gray-400 hover:text-indigo-600 transition-colors"
              >
                <svg class="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                  <path fill-rule="evenodd" d="M4 2a1 1 0 011 1v2.101a7.002 7.002 0 0111.601 2.566 1 1 0 11-1.885.666A5.002 5.002 0 005.999 7H9a1 1 0 010 2H4a1 1 0 01-1-1V3a1 1 0 011-1zm.008 9.057a1 1 0 011.276.61A5.002 5.002 0 0014.001 13H11a1 1 0 110-2h5a1 1 0 011 1v5a1 1 0 11-2 0v-2.101a7.002 7.002 0 01-11.601-2.566 1 1 0 01.61-1.276z" clip-rule="evenodd"></path>
                </svg>
              </button>
              <button
                @click="exitConversation"
                title="返回首页"
                class="text-gray-400 hover:text-gray-600 transition-colors"
              >
                <svg
                  xmlns="http://www.w3.org/2000/svg"
                  class="h-6 w-6"
                  fill="none"
                  viewBox="0 0 24 24"
                  stroke="currentColor"
                  stroke-width="2"
                >
                  <path stroke-linecap="round" stroke-linejoin="round" d="M6 18L18 6M6 6l12 12" />
                </svg>
              </button>
            </div>
          </div>
        </div>

        <!-- 聊天区域 -->
        <div class="flex-1 p-6 overflow-y-auto space-y-6 relative" ref="chatArea">
          <transition name="fade">
            <InspirationLoading v-if="isInitialLoading" />
          </transition>
          <ChatBubble
            v-for="(message, index) in chatMessages"
            :key="index"
            :message="message.content"
            :type="message.type"
          />
        </div>

        <!-- 输入区域 -->
        <div class="p-4 border-t border-gray-200 bg-gray-50">
          <ConversationInput
            :ui-control="currentUIControl"
            :loading="novelStore.isLoading"
            @submit="handleUserInput"
          />
        </div>
      </div>

      <!-- 蓝图确认界面 -->
      <BlueprintConfirmation
        v-if="showBlueprintConfirmation"
        :ai-message="confirmationMessage"
        @blueprint-generated="handleBlueprintGenerated"
        @back="backToConversation"
      />

      <!-- 大纲展示界面 -->
      <BlueprintDisplay
        v-if="showBlueprint"
        :blueprint="completedBlueprint"
        :ai-message="blueprintMessage"
        @confirm="handleConfirmBlueprint"
        @regenerate="handleRegenerateBlueprint"
      />

      <section v-if="showBlueprint" class="mt-6 space-y-4">
        <div
          v-if="inspirationLoading"
          class="flex items-center gap-3 rounded-2xl border border-indigo-100 bg-white/80 px-4 py-3 text-sm text-indigo-700"
        >
          <span class="w-4 h-4 border-2 border-indigo-200 border-t-indigo-600 rounded-full animate-spin"></span>
          Inspiration Engine 正在生成結構化草案...
        </div>
        <div
          v-else-if="inspirationError"
          class="rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3 text-sm text-rose-700"
        >
          {{ inspirationError }}
        </div>
        <div v-else-if="inspirationDraft" class="space-y-4">
          <div class="bg-white/80 border border-slate-100 rounded-2xl shadow-sm p-6">
            <div class="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p class="text-xs uppercase tracking-widest text-slate-400">Inspiration Draft</p>
                <h3 class="text-xl font-semibold text-slate-900 mt-1">{{ inspirationDraft.seed_text }}</h3>
                <p class="text-sm text-slate-500">Scope: {{ inspirationDraft.scope }} · Strictness {{ inspirationDraft.strictness.toFixed(2) }}</p>
              </div>
              <p class="text-xs text-slate-400">
                生成於 {{ new Date(inspirationDraft.generated_at).toLocaleString() }}
              </p>
            </div>
            <dl class="mt-4 grid md:grid-cols-3 gap-4 text-sm">
              <div class="p-4 rounded-xl bg-slate-50">
                <dt class="font-semibold text-slate-600 mb-1">能源/宗教</dt>
                <dd class="text-slate-800">{{ inspirationDraft.world_seed.energy }}</dd>
                <dd class="text-slate-500 text-xs mt-1">{{ inspirationDraft.world_seed.religion }}</dd>
              </div>
              <div class="p-4 rounded-xl bg-slate-50">
                <dt class="font-semibold text-slate-600 mb-1">政治/科技</dt>
                <dd class="text-slate-800">{{ inspirationDraft.world_seed.politics }}</dd>
                <dd class="text-slate-500 text-xs mt-1">{{ inspirationDraft.world_seed.technology }}</dd>
              </div>
              <div class="p-4 rounded-xl bg-slate-50">
                <dt class="font-semibold text-slate-600 mb-1">氣候/時間</dt>
                <dd class="text-slate-800">{{ inspirationDraft.world_seed.climate }}</dd>
                <dd class="text-slate-500 text-xs mt-1">{{ inspirationDraft.world_seed.time_rules }}</dd>
              </div>
            </dl>
          </div>

          <div class="grid lg:grid-cols-2 gap-4">
            <div class="bg-white/80 border border-slate-100 rounded-2xl shadow-sm p-5">
              <h4 class="text-sm font-semibold text-slate-600 mb-3">角色原型</h4>
              <ul class="space-y-3 text-sm text-slate-700">
                <li
                  v-for="arch in inspirationDraft.archetypes"
                  :key="arch.name + arch.motivation"
                  class="p-3 rounded-xl bg-slate-50 border border-slate-100"
                >
                  <p class="font-semibold text-slate-900">{{ arch.name }}</p>
                  <p>動機：{{ arch.motivation }}</p>
                  <p>缺陷：{{ arch.flaw }}</p>
                  <p>創傷：{{ arch.trauma }}</p>
                </li>
              </ul>
            </div>
            <div class="bg-white/80 border border-slate-100 rounded-2xl shadow-sm p-5">
              <h4 class="text-sm font-semibold text-slate-600 mb-3">技能樹</h4>
              <p class="text-slate-800 text-sm mb-2">{{ inspirationDraft.skill_tree.core_system }}</p>
              <ul class="space-y-2 text-sm text-slate-700">
                <li
                  v-for="branch in inspirationDraft.skill_tree.branches"
                  :key="branch.name + branch.cost"
                  class="p-3 rounded-xl bg-slate-50 border border-slate-100"
                >
                  <p class="font-semibold text-slate-900">{{ branch.name }}</p>
                  <p>成本：{{ branch.cost }}</p>
                  <p>解鎖：{{ branch.unlock }}</p>
                  <p>克制：{{ branch.counter }}</p>
                </li>
              </ul>
            </div>
          </div>

          <div class="grid lg:grid-cols-3 gap-4">
            <div class="bg-white/80 border border-slate-100 rounded-2xl shadow-sm p-5">
              <h4 class="text-sm font-semibold text-slate-600 mb-3">地理與建築</h4>
              <ul class="space-y-2 text-sm text-slate-700">
                <li v-for="geo in inspirationDraft.geo_assets" :key="geo.name" class="p-3 rounded-xl bg-slate-50 border border-slate-100">
                  <p class="font-semibold text-slate-900">{{ geo.name }}</p>
                  <p>{{ geo.description }}</p>
                  <p class="text-xs text-slate-500 mt-1">象徵：{{ geo.symbolism }} · 風險：{{ geo.hazards }}</p>
                </li>
              </ul>
            </div>
            <div class="bg-white/80 border border-slate-100 rounded-2xl shadow-sm p-5">
              <h4 class="text-sm font-semibold text-slate-600 mb-3">道具與神器</h4>
              <ul class="space-y-2 text-sm text-slate-700">
                <li v-for="item in inspirationDraft.artifacts" :key="item.name" class="p-3 rounded-xl bg-slate-50 border border-slate-100">
                  <p class="font-semibold text-slate-900">{{ item.name }}</p>
                  <p>能力：{{ item.ability }}</p>
                  <p class="text-xs text-slate-500 mt-1">來源：{{ item.origin }} · 限制：{{ item.limitation }}</p>
                </li>
              </ul>
            </div>
            <div class="bg-white/80 border border-slate-100 rounded-2xl shadow-sm p-5">
              <h4 class="text-sm font-semibold text-slate-600 mb-3">勢力與派系</h4>
              <ul class="space-y-2 text-sm text-slate-700">
                <li v-for="faction in inspirationDraft.factions" :key="faction.name" class="p-3 rounded-xl bg-slate-50 border border-slate-100">
                  <p class="font-semibold text-slate-900">{{ faction.name }}</p>
                  <p>信條：{{ faction.doctrine }}</p>
                  <p>目標：{{ faction.goal }}</p>
                  <p class="text-xs text-slate-500 mt-1">弱點：{{ faction.weakness }}</p>
                </li>
              </ul>
            </div>
          </div>

          <div class="grid lg:grid-cols-2 gap-4">
            <div class="bg-white/80 border border-slate-100 rounded-2xl shadow-sm p-5">
              <div class="flex items-center justify-between mb-3">
                <h4 class="text-sm font-semibold text-slate-600">資源庫引用</h4>
                <span v-if="selectedPersona" class="text-xs px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-100">
                  Persona: {{ selectedPersona }}
                </span>
              </div>
              <p v-if="!inspirationDraft.resource_context?.length" class="text-xs text-slate-500">未引入資源庫摘要</p>
              <ul v-else class="space-y-2 text-sm text-slate-700 max-h-64 overflow-auto">
                <li
                  v-for="res in inspirationDraft.resource_context"
                  :key="res.name + res.type"
                  class="p-3 rounded-xl bg-slate-50 border border-slate-100"
                >
                  <p class="font-semibold text-slate-900">{{ res.name }}</p>
                  <p class="text-xs text-slate-500 capitalize">{{ res.type || 'resource' }}</p>
                  <p class="text-slate-700 text-sm mt-1">{{ res.summary || '（無摘要）' }}</p>
                  <div v-if="res.tags?.length" class="flex flex-wrap gap-1 mt-2">
                    <span v-for="tag in res.tags" :key="tag" class="text-[11px] px-2 py-0.5 rounded-full bg-slate-100 text-slate-600">{{ tag }}</span>
                  </div>
                </li>
              </ul>
            </div>
            <div class="bg-white/80 border border-slate-100 rounded-2xl shadow-sm p-5">
              <h4 class="text-sm font-semibold text-slate-600 mb-3">素材庫引用</h4>
              <p v-if="!inspirationDraft.material_context?.length" class="text-xs text-slate-500">未引入素材摘要</p>
              <ul v-else class="space-y-2 text-sm text-slate-700 max-h-64 overflow-auto">
                <li
                  v-for="mat in inspirationDraft.material_context"
                  :key="mat.title + mat.summary"
                  class="p-3 rounded-xl bg-slate-50 border border-slate-100"
                >
                  <p class="font-semibold text-slate-900">{{ mat.title }}</p>
                  <p class="text-slate-700 text-sm mt-1">{{ mat.summary || '（無摘要）' }}</p>
                  <div v-if="mat.tags?.length" class="flex flex-wrap gap-1 mt-2">
                    <span v-for="tag in mat.tags" :key="tag" class="text-[11px] px-2 py-0.5 rounded-full bg-amber-50 text-amber-700 border border-amber-100">{{ tag }}</span>
                  </div>
                </li>
              </ul>
            </div>
          </div>

          <div
            v-if="inspirationEvaluation"
            class="bg-white/80 border border-slate-100 rounded-2xl shadow-sm p-5"
          >
            <div class="flex flex-wrap items-center justify-between gap-4 mb-4">
              <div>
                <p class="text-xs uppercase tracking-widest text-slate-400">Idea Evaluator</p>
                <h4 class="text-lg font-semibold text-slate-900">四維評分</h4>
                <p class="text-sm text-slate-500">{{ inspirationEvaluation.suggested_action }}</p>
              </div>
              <span
                class="px-3 py-1 text-xs rounded-full border"
                :class="inspirationEvaluation.decided_by_council ? 'border-emerald-200 text-emerald-700 bg-emerald-50' : 'border-slate-200 text-slate-600 bg-slate-50'"
              >
                {{ inspirationEvaluation.decided_by_council ? '建議送審 Council' : '暫不需要 Council' }}
              </span>
            </div>
            <div class="grid md:grid-cols-4 gap-3 text-center text-sm">
              <div v-for="(value, key) in evaluationEntries" :key="key" class="rounded-xl bg-slate-50 border border-slate-100 p-3">
                <p class="text-xs uppercase tracking-widest text-slate-400">{{ value.label }}</p>
                <p class="text-2xl font-semibold text-slate-900 mt-1">{{ value.score }}</p>
              </div>
            </div>
            <ul class="mt-4 list-disc text-sm text-slate-700 pl-5 space-y-1">
              <li v-for="comment in inspirationEvaluation.comments" :key="comment">{{ comment }}</li>
            </ul>
            <div class="mt-5 flex flex-wrap items-center gap-3">
              <button
                class="px-4 py-2 rounded-lg text-sm font-semibold shadow bg-emerald-600 text-white hover:bg-emerald-700 disabled:opacity-60"
                :disabled="adoptingDraft"
                @click="handleAdoptDraft"
              >
                {{ adoptingDraft ? '同步中…' : '存入創世圖譜' }}
              </button>
              <p v-if="adoptFeedback" class="text-sm" :class="adoptFeedback.includes('失敗') ? 'text-rose-600' : 'text-emerald-700'">
                {{ adoptFeedback }}
              </p>
            </div>
          </div>

          <div v-if="novelStore.currentProject" class="grid lg:grid-cols-2 gap-4">
            <div class="bg-white/80 border border-slate-100 rounded-2xl shadow-sm p-5">
              <div class="flex items-center justify-between gap-3 mb-3">
                <div>
                  <p class="text-xs uppercase tracking-widest text-slate-400">Creative Graph</p>
                  <h4 class="text-lg font-semibold text-slate-900">已採納靈感節點</h4>
                  <p class="text-xs text-slate-500">同步 Inspiration Hub 後可在此建立分支</p>
                </div>
                <button
                  class="text-xs font-semibold px-3 py-1 rounded-full border border-slate-200 text-slate-600 hover:border-slate-300 disabled:opacity-60"
                  @click="loadCreativeNodes"
                  :disabled="creativeLoading"
                  type="button"
                >
                  {{ creativeLoading ? '載入中…' : '重新整理' }}
                </button>
              </div>
              <div v-if="creativeLoading" class="text-sm text-slate-500 py-4">讀取節點中...</div>
              <ul v-else-if="creativeNodes.length" class="space-y-3 max-h-72 overflow-y-auto pr-1 text-sm text-slate-700">
                <li
                  v-for="node in creativeNodes"
                  :key="node.id"
                  class="p-3 rounded-xl bg-slate-50 border border-slate-100"
                >
                  <div class="flex items-center justify-between gap-2">
                    <p class="font-semibold text-slate-900">{{ node.name }}</p>
                    <span class="text-xs text-slate-500">v{{ node.version }}</span>
                  </div>
                  <p class="text-xs text-slate-500">{{ node.type }} · 更新於 {{ formatTimestamp(node.updated_at) }}</p>
                  <p class="mt-1 text-slate-700">{{ node.summary }}</p>
                  <button
                    type="button"
                    class="mt-2 text-xs text-indigo-600 font-semibold hover:text-indigo-700"
                    @click="prefillBranch(node)"
                  >
                    帶入此節點建立分支
                  </button>
                </li>
              </ul>
              <p v-else class="text-sm text-slate-500">尚未儲存任何創世節點，請先採納靈感草案。</p>
              <form class="mt-4 space-y-3" @submit.prevent="handleBranchNode">
                <div>
                  <label class="text-xs font-semibold text-slate-500 mb-1 block">選擇節點</label>
                  <select
                    v-model="branchForm.nodeId"
                    class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-100"
                    :disabled="!creativeNodes.length"
                  >
                    <option disabled value="">請選擇要分支的節點</option>
                    <option v-for="node in creativeNodes" :key="node.id" :value="node.id">
                      {{ node.name }} · v{{ node.version }}
                    </option>
                  </select>
                </div>
                <div>
                  <label class="text-xs font-semibold text-slate-500 mb-1 block">新節點名稱（可選）</label>
                  <input
                    v-model="branchForm.name"
                    type="text"
                    class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-100"
                    placeholder="例如：{{ inspirationDraft.seed_text }} · 分支"
                  />
                </div>
                <div>
                  <label class="text-xs font-semibold text-slate-500 mb-1 block">摘要（可選）</label>
                  <textarea
                    v-model="branchForm.summary"
                    rows="3"
                    class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm bg-white focus:outline-none focus:ring-2 focus:ring-indigo-100"
                    placeholder="補充此分支的差異、用途或限制"
                  ></textarea>
                </div>
                <div class="flex items-center gap-3">
                  <button
                    type="submit"
                    class="px-4 py-2 rounded-lg text-sm font-semibold shadow bg-indigo-600 text-white hover:bg-indigo-700 disabled:opacity-60"
                    :disabled="branching || !branchForm.nodeId || !creativeNodes.length"
                  >
                    {{ branching ? '建立中…' : '建立分支' }}
                  </button>
                  <p
                    v-if="branchFeedback"
                    class="text-sm"
                    :class="branchFeedback.includes('失敗') ? 'text-rose-600' : 'text-emerald-700'"
                  >
                    {{ branchFeedback }}
                  </p>
                </div>
              </form>
            </div>

            <div class="bg-white/80 border border-slate-100 rounded-2xl shadow-sm p-5">
              <div class="flex items-center justify-between gap-3 mb-3">
                <div>
                  <p class="text-xs uppercase tracking-widest text-slate-400">Idea Evaluator</p>
                  <h4 class="text-lg font-semibold text-slate-900">評估歷史</h4>
                  <p class="text-xs text-slate-500">記錄 Inspiration Engine 的所有評分</p>
                </div>
                <button
                  class="text-xs font-semibold px-3 py-1 rounded-full border border-slate-200 text-slate-600 hover:border-slate-300 disabled:opacity-60"
                  @click="loadEvaluationLogs"
                  :disabled="evaluationLoading"
                  type="button"
                >
                  {{ evaluationLoading ? '載入中…' : '重新整理' }}
                </button>
              </div>
              <div v-if="evaluationLoading" class="text-sm text-slate-500 py-4">讀取評估記錄中...</div>
              <ul v-else-if="evaluationLogs.length" class="space-y-3 max-h-72 overflow-y-auto pr-1 text-sm text-slate-700">
                <li
                  v-for="log in evaluationLogs"
                  :key="log.id"
                  class="p-3 rounded-xl bg-slate-50 border border-slate-100"
                >
                  <div class="flex items-center justify-between gap-3">
                    <p class="font-semibold text-slate-900">{{ formatTimestamp(log.created_at) }}</p>
                    <span
                      class="text-xs px-2 py-0.5 rounded-full"
                      :class="log.decided_by_council ? 'bg-emerald-50 text-emerald-700' : 'bg-slate-100 text-slate-600'"
                    >
                      {{ log.decided_by_council ? '建議送審' : '僅內部評估' }}
                    </span>
                  </div>
                  <p class="text-xs text-slate-500">
                    novelty {{ log.novelty.toFixed(2) }} · consistency {{ log.consistency.toFixed(2) }} ·
                    coherence {{ log.coherence.toFixed(2) }} · usability {{ log.usability.toFixed(2) }}
                  </p>
                  <ul class="mt-2 space-y-1 text-xs text-slate-600">
                    <li v-for="comment in log.comments" :key="comment">• {{ comment }}</li>
                  </ul>
                </li>
              </ul>
              <p v-else class="text-sm text-slate-500">尚無評估記錄，先觸發一次 Idea Evaluator 吧。</p>
            </div>
          </div>

          <div v-if="novelStore.currentProject" class="grid lg:grid-cols-2 gap-4">
            <div class="bg-white/80 border border-slate-100 rounded-2xl shadow-sm p-5">
              <div class="flex items-center justify-between mb-3">
                <div>
                  <p class="text-xs uppercase tracking-wide text-slate-400">Graph Links</p>
                  <h4 class="text-lg font-semibold text-slate-900">節點關聯</h4>
                  <p class="text-xs text-slate-500">建立角色/場景/派系之間的語意關係</p>
                </div>
                <button class="text-xs text-slate-500 underline" :disabled="edgesLoading" @click="loadCreativeEdges">
                  {{ edgesLoading ? '載入中…' : '刷新' }}
                </button>
              </div>
              <div v-if="edgesLoading" class="text-sm text-slate-500 py-3">載入關聯資料…</div>
              <div v-else class="max-h-60 overflow-y-auto text-sm">
                <p v-if="!creativeEdges.length" class="text-slate-400">尚無關聯，先建立一筆看看吧。</p>
                <ul v-else class="divide-y divide-slate-100">
                  <li
                    v-for="edge in creativeEdges"
                    :key="edge.id"
                    class="py-2 flex items-start justify-between gap-2"
                  >
                    <div>
                      <p class="font-semibold text-slate-800">{{ edge.rel }}</p>
                      <p class="text-xs text-slate-500">
                        {{ edge.src_id }} → {{ edge.dst_id }} · {{ new Date(edge.created_at).toLocaleString() }}
                      </p>
                      <p v-if="edge.note" class="text-xs text-slate-600 mt-1">{{ edge.note }}</p>
                    </div>
                    <span v-if="edge.weight" class="text-xs text-slate-500">weight {{ edge.weight }}</span>
                  </li>
                </ul>
              </div>
            </div>

            <div class="bg-white/80 border border-slate-100 rounded-2xl shadow-sm p-5">
              <h4 class="text-sm font-semibold text-slate-700 mb-3">建立新關聯</h4>
              <div class="space-y-3 text-sm">
                <label class="block">
                  <span class="text-xs text-slate-500">來源節點</span>
                  <select
                    v-model.number="linkForm.srcId"
                    class="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-indigo-100"
                  >
                    <option disabled value="">選擇來源</option>
                    <option v-for="node in linkableNodes" :key="node.value" :value="node.value">{{ node.label }}</option>
                  </select>
                </label>
                <label class="block">
                  <span class="text-xs text-slate-500">目標節點</span>
                  <select
                    v-model.number="linkForm.dstId"
                    class="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-indigo-100"
                  >
                    <option disabled value="">選擇目標</option>
                    <option v-for="node in linkableNodes" :key="node.value" :value="node.value">{{ node.label }}</option>
                  </select>
                </label>
                <label class="block">
                  <span class="text-xs text-slate-500">關係類型</span>
                  <input
                    v-model="linkForm.rel"
                    type="text"
                    class="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-100"
                    placeholder="ally / rival / references"
                  />
                </label>
                <label class="block">
                  <span class="text-xs text-slate-500">備註（可選）</span>
                  <textarea
                    v-model="linkForm.note"
                    rows="2"
                    class="mt-1 w-full rounded-xl border border-slate-200 px-3 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-100"
                  ></textarea>
                </label>
                <div class="flex items-center gap-3">
                  <button
                    class="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700 disabled:opacity-60"
                    :disabled="linking || !linkForm.srcId || !linkForm.dstId || !linkForm.rel"
                    @click="handleLinkEdges"
                  >
                    {{ linking ? '建立中…' : '建立關聯' }}
                  </button>
                  <p
                    v-if="linkFeedback"
                    class="text-xs"
                    :class="linkFeedback.includes('失敗') || linkFeedback.includes('錯') ? 'text-rose-600' : 'text-emerald-600'"
                  >
                    {{ linkFeedback }}
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, nextTick, onMounted, computed, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useNovelStore } from '@/stores/novel'
import type { UIControl, Blueprint } from '@/api/novel'
import {
  InspirationAPI,
  type InspirationDraftResponse,
  type IdeaEvaluation,
  type CreativeNode,
  type CreativeEdge,
  type IdeaEvaluationRecord
} from '@/api/inspiration'
import ChatBubble from '@/components/ChatBubble.vue'
import ConversationInput from '@/components/ConversationInput.vue'
import BlueprintConfirmation from '@/components/BlueprintConfirmation.vue'
import BlueprintDisplay from '@/components/BlueprintDisplay.vue'
import InspirationLoading from '@/components/InspirationLoading.vue'
import { globalAlert } from '@/composables/useAlert'

interface ChatMessage {
  content: string
  type: 'user' | 'ai'
}

const router = useRouter()
const route = useRoute()
const novelStore = useNovelStore()

const conversationStarted = ref(false)
const isInitialLoading = ref(false)
const showBlueprintConfirmation = ref(false)
const showBlueprint = ref(false)
const chatMessages = ref<ChatMessage[]>([])
const currentUIControl = ref<UIControl | null>(null)
const currentTurn = ref(0)
const completedBlueprint = ref<Blueprint | null>(null)
const confirmationMessage = ref('')
const blueprintMessage = ref('')
const chatArea = ref<HTMLElement>()
const inspirationDraft = ref<InspirationDraftResponse | null>(null)
const inspirationEvaluation = ref<IdeaEvaluation | null>(null)
const inspirationLoading = ref(false)
const inspirationError = ref<string | null>(null)
const selectedPersona = ref('')
const personaOptions = ['INTJ', 'ENTP', 'INFJ', 'ENFP', 'ISTJ', 'ISFJ', 'ESTP', 'ESFP']
const includeResources = ref(true)
const includeMaterials = ref(true)
const showAdvancedControls = ref(false)
const adoptingDraft = ref(false)
const adoptFeedback = ref<string | null>(null)
const creativeNodes = ref<CreativeNode[]>([])
const creativeEdges = ref<CreativeEdge[]>([])
const evaluationLogs = ref<IdeaEvaluationRecord[]>([])
const creativeLoading = ref(false)
const edgesLoading = ref(false)
const evaluationLoading = ref(false)
const branchForm = reactive<{ nodeId: number | null; name: string; summary: string }>({
  nodeId: null,
  name: '',
  summary: ''
})
const branching = ref(false)
const branchFeedback = ref<string | null>(null)
const linkForm = reactive<{ srcId: number | null; dstId: number | null; rel: string; weight?: number | null; note: string }>({
  srcId: null,
  dstId: null,
  rel: '',
  weight: null,
  note: ''
})
const linking = ref(false)
const linkFeedback = ref<string | null>(null)

const loadCreativeNodes = async () => {
  if (!novelStore.currentProject) {
    creativeNodes.value = []
    return
  }
  creativeLoading.value = true
  try {
    creativeNodes.value = await InspirationAPI.fetchCreativeNodes(novelStore.currentProject.id, { limit: 100 })
  } catch (error) {
    console.error('載入創世節點失敗', error)
  } finally {
    creativeLoading.value = false
  }
}

const loadCreativeEdges = async () => {
  if (!novelStore.currentProject) {
    creativeEdges.value = []
    return
  }
  edgesLoading.value = true
  try {
    creativeEdges.value = await InspirationAPI.fetchCreativeEdges(novelStore.currentProject.id)
  } catch (error) {
    console.error('載入節點關聯失敗', error)
  } finally {
    edgesLoading.value = false
  }
}

const loadEvaluationLogs = async () => {
  if (!novelStore.currentProject) {
    evaluationLogs.value = []
    return
  }
  evaluationLoading.value = true
  try {
    evaluationLogs.value = await InspirationAPI.fetchEvaluationLogs(novelStore.currentProject.id, { limit: 20 })
  } catch (error) {
    console.error('載入評估歷史失敗', error)
  } finally {
    evaluationLoading.value = false
  }
}

const refreshCreativeData = async () => {
  await Promise.all([loadCreativeNodes(), loadCreativeEdges(), loadEvaluationLogs()])
}

const prefillBranch = (node: CreativeNode) => {
  branchForm.nodeId = node.id
  branchForm.name = `${node.name} · β`
  branchForm.summary = node.summary || ''
}

const handleBranchNode = async () => {
  const nodeId = Number(branchForm.nodeId)
  if (!Number.isFinite(nodeId)) {
    branchFeedback.value = '請先選擇要分支的節點'
    return
  }
  if (!novelStore.currentProject) {
    branchFeedback.value = '缺少專案 ID'
    return
  }
  branching.value = true
  branchFeedback.value = null
  try {
    const node = await InspirationAPI.branchNode({
      project_id: novelStore.currentProject.id,
      node_id: nodeId,
      name: branchForm.name || undefined,
      summary: branchForm.summary || undefined,
    })
    branchFeedback.value = `已建立 ${node.name} v${node.version}`
    branchForm.nodeId = node.id
    await loadCreativeNodes()
  } catch (error) {
    branchFeedback.value = error instanceof Error ? error.message : '建立分支失敗'
  } finally {
    branching.value = false
  }
}

const formatTimestamp = (value: string) => {
  try {
    return new Date(value).toLocaleString()
  } catch {
    return value
  }
}

const linkableNodes = computed(() => creativeNodes.value.map((node) => ({ label: `${node.name} · v${node.version}`, value: node.id })))

const handleLinkEdges = async () => {
  if (!novelStore.currentProject) {
    linkFeedback.value = '缺少專案 ID'
    return
  }
  if (!linkForm.srcId || !linkForm.dstId) {
    linkFeedback.value = '請選擇來源與目標節點'
    return
  }
  if (linkForm.srcId === linkForm.dstId) {
    linkFeedback.value = '來源與目標不可相同'
    return
  }
  if (!linkForm.rel.trim()) {
    linkFeedback.value = '請輸入關係類型'
    return
  }
  linking.value = true
  linkFeedback.value = null
  try {
    await InspirationAPI.linkEdges({
      project_id: novelStore.currentProject.id,
      src_id: linkForm.srcId,
      dst_id: linkForm.dstId,
      rel: linkForm.rel.trim(),
      weight: typeof linkForm.weight === 'number' ? linkForm.weight : undefined,
      note: linkForm.note || undefined,
    })
    linkFeedback.value = '已建立關聯'
    linkForm.note = ''
    await loadCreativeEdges()
  } catch (error) {
    linkFeedback.value = error instanceof Error ? error.message : '建立關聯失敗'
  } finally {
    linking.value = false
  }
}

const goToCaptureEntry = () => {
  const queryProjectId = route.query.project_id
  const projectId = typeof queryProjectId === 'string' ? queryProjectId : undefined
  router.push({
    name: 'InspirationCapture',
    query: projectId ? { project_id: projectId } : undefined,
  })
}

const goBack = () => {
  router.push('/')
}

// 清空所有状态，开始新的灵感对话
const resetInspirationMode = () => {
  conversationStarted.value = false
  isInitialLoading.value = false
  showBlueprintConfirmation.value = false
  showBlueprint.value = false
  chatMessages.value = []
  currentUIControl.value = null
  currentTurn.value = 0
  completedBlueprint.value = null
  confirmationMessage.value = ''
  blueprintMessage.value = ''
  inspirationDraft.value = null
  inspirationEvaluation.value = null
  inspirationError.value = null
  inspirationLoading.value = false
  showAdvancedControls.value = false
  creativeNodes.value = []
  evaluationLogs.value = []
  branchForm.nodeId = null
  branchForm.name = ''
  branchForm.summary = ''
  branchFeedback.value = null
  
  // 清空 store 中的当前项目和对话状态
  novelStore.setCurrentProject(null)
  novelStore.currentConversationState = {}
}

const exitConversation = async () => {
  const confirmed = await globalAlert.showConfirm('确定要退出灵感模式吗？当前进度可能会丢失。', '退出确认')
  if (confirmed) {
    resetInspirationMode()
    router.push('/')
  }
}

const handleRestart = async () => {
  const confirmed = await globalAlert.showConfirm('确定要重新开始吗？当前对话内容将会丢失。', '重新开始确认')
  if (confirmed) {
    await startConversation()
  }
}

const backToConversation = () => {
  showBlueprintConfirmation.value = false
}

const startConversation = async () => {
  // 重置所有状态，开始全新的对话
  resetInspirationMode()
  conversationStarted.value = true
  isInitialLoading.value = true
  
  try {
    await novelStore.createProject('未命名灵感', '开始灵感模式')
    await refreshCreativeData()
    
    // 发起第一次对话
    await handleUserInput(null)
  } catch (error) {
    console.error('启动灵感模式失败:', error)
    globalAlert.showError(`无法开始灵感模式: ${error instanceof Error ? error.message : '未知错误'}`, '启动失败')
    resetInspirationMode() // 失败时重置回初始状态
  }
}

const restoreConversation = async (projectId: string) => {
  try {
    await novelStore.loadProject(projectId)
    const project = novelStore.currentProject
    await refreshCreativeData()
    if (project && project.conversation_history) {
      conversationStarted.value = true
      chatMessages.value = project.conversation_history.map((item): ChatMessage | null => {
        if (item.role === 'user') {
          try {
            const userInput = JSON.parse(item.content)
            return { content: userInput.value, type: 'user' }
          } catch {
            return { content: item.content, type: 'user' }
          }
        } else { // assistant
          try {
            const assistantOutput = JSON.parse(item.content)
            return { content: assistantOutput.ai_message, type: 'ai' }
          } catch {
            return { content: item.content, type: 'ai' }
          }
        }
      }).filter((msg): msg is ChatMessage => msg !== null && msg.content !== null) // 过滤掉空的 user message

      const lastAssistantMsgStr = project.conversation_history.filter(m => m.role === 'assistant').pop()?.content
      if (lastAssistantMsgStr) {
        const lastAssistantMsg = JSON.parse(lastAssistantMsgStr)
        
        if (lastAssistantMsg.is_complete) {
          // 如果对话已完成，直接显示蓝图确认界面
          confirmationMessage.value = lastAssistantMsg.ai_message
          showBlueprintConfirmation.value = true
        } else {
          // 否则，恢复对话
          currentUIControl.value = lastAssistantMsg.ui_control
        }
      }
      // 计算当前轮次
      currentTurn.value = project.conversation_history.filter(m => m.role === 'assistant').length
      await scrollToBottom()
    }
  } catch (error) {
    console.error('恢复对话失败:', error)
    globalAlert.showError(`无法恢复对话: ${error instanceof Error ? error.message : '未知错误'}`, '加载失败')
    resetInspirationMode()
  }
}

const handleUserInput = async (userInput: any) => {
  try {
    // 如果有用户输入，添加到聊天记录
    if (userInput && userInput.value) {
      chatMessages.value.push({
        content: userInput.value,
        type: 'user'
      })
      await scrollToBottom()
    }

    const response = await novelStore.sendConversation(userInput)

    // 首次加载完成后，关闭加载动画
    if (isInitialLoading.value) {
      isInitialLoading.value = false
    }

    // 添加AI回复到聊天记录
    chatMessages.value.push({
      content: response.ai_message,
      type: 'ai'
    })
    currentTurn.value++

    await scrollToBottom()

    if (response.is_complete && response.ready_for_blueprint) {
      // 对话完成，显示蓝图确认界面
      confirmationMessage.value = response.ai_message
      showBlueprintConfirmation.value = true
    } else if (response.is_complete) {
      // 向后兼容：直接生成蓝图（如果后端还没更新）
      await handleGenerateBlueprint()
    } else {
      // 继续对话
      currentUIControl.value = response.ui_control
    }
  } catch (error) {
    console.error('对话失败:', error)
    // 确保在出错时也停止初始加载状态
    if (isInitialLoading.value) {
      isInitialLoading.value = false
    }
    globalAlert.showError(`抱歉，与AI连接时遇到问题: ${error instanceof Error ? error.message : '未知错误'}`, '通信失败')
    // 停止加载并返回初始界面
    resetInspirationMode()
  }
}

const handleGenerateBlueprint = async () => {
  try {
    const response = await novelStore.generateBlueprint()
    handleBlueprintGenerated(response)
  } catch (error) {
    console.error('生成蓝图失败:', error)
    globalAlert.showError(`生成蓝图失败: ${error instanceof Error ? error.message : '未知错误'}`, '生成失败')
  }
}

const handleBlueprintGenerated = (response: any) => {
  console.log('收到蓝图生成完成事件:', response)
  completedBlueprint.value = response.blueprint
  blueprintMessage.value = response.ai_message
  showBlueprintConfirmation.value = false
  showBlueprint.value = true
  const seedHint =
    response?.blueprint?.one_sentence_summary ||
    response?.blueprint?.title ||
    response?.blueprint?.genre ||
    '未命名靈感'
  requestInspirationDraft(seedHint, response?.blueprint)
}

const handleRegenerateBlueprint = () => {
  showBlueprint.value = false
  showBlueprintConfirmation.value = true
}

const handleConfirmBlueprint = async () => {
  if (!completedBlueprint.value) {
    globalAlert.showError('蓝图数据缺失，请重新生成或稍后重试。', '保存失败')
    return
  }
  try {
    await novelStore.saveBlueprint(completedBlueprint.value)
    // 跳转到写作工作台
    if (novelStore.currentProject) {
      router.push(`/novel/${novelStore.currentProject.id}`)
    }
  } catch (error) {
    console.error('保存蓝图失败:', error)
    globalAlert.showError(`保存蓝图失败: ${error instanceof Error ? error.message : '未知错误'}`, '保存失败')
  }
}

const scrollToBottom = async () => {
  await nextTick()
  if (chatArea.value) {
    chatArea.value.scrollTop = chatArea.value.scrollHeight
  }
}

const requestInspirationDraft = async (seedHint: string, blueprint?: Blueprint | null) => {
  inspirationLoading.value = true
  inspirationError.value = null
  inspirationDraft.value = null
  inspirationEvaluation.value = null
  try {
    const payload = {
      project_id: novelStore.currentProject?.id,
      seed_text: seedHint,
      scope: 'world' as const,
      strictness: 0.6,
      tags: blueprint?.genre ? [blueprint.genre] : [],
      context: blueprint?.full_synopsis || blueprint?.one_sentence_summary || null,
      persona: selectedPersona.value || null,
      include_resources: includeResources.value,
      include_materials: includeMaterials.value,
    }
    inspirationDraft.value = await InspirationAPI.generateDraft(payload)
    inspirationEvaluation.value = await InspirationAPI.evaluateIdea({
      seed_text: seedHint,
      scope: payload.scope,
      summary: payload.context,
      project_id: novelStore.currentProject?.id
    })
    if (novelStore.currentProject) {
      await loadEvaluationLogs()
    }
  } catch (error) {
    inspirationError.value = error instanceof Error ? error.message : '生成靈感草稿失敗'
  } finally {
    inspirationLoading.value = false
  }
}

const handleAdoptDraft = async () => {
  if (!inspirationDraft.value || !novelStore.currentProject) {
    globalAlert.showError('尚未生成靈感草案或缺少專案 ID', '無法儲存')
    return
  }
  adoptingDraft.value = true
  adoptFeedback.value = null
  try {
    const nodes = await InspirationAPI.adoptDraft({
      project_id: novelStore.currentProject.id,
      draft: inspirationDraft.value,
    })
    adoptFeedback.value = `已同步 ${nodes.length} 個靈感節點至創世圖譜`
    await loadCreativeNodes()
  } catch (error) {
    adoptFeedback.value = error instanceof Error ? error.message : '儲存失敗'
  } finally {
    adoptingDraft.value = false
  }
}

const evaluationEntries = computed(() => {
  if (!inspirationEvaluation.value) {
    return {}
  }
  const mapping: Record<string, string> = {
    novelty: '創新度',
    consistency: '一致性',
    coherence: '連貫性',
    usability: '可用性',
  }
  return Object.entries(mapping).reduce<Record<string, { label: string; score: string }>>((acc, [key, label]) => {
    const score = inspirationEvaluation.value?.[key as keyof IdeaEvaluation]
    acc[key] = {
      label,
      score: typeof score === 'number' ? score.toFixed(2) : '0.00',
    }
    return acc
  }, {})
})

onMounted(() => {
  const projectId = route.query.project_id as string
  if (projectId) {
    restoreConversation(projectId)
  } else {
    // 每次进入灵感模式都重置状态，确保没有缓存
    resetInspirationMode()
  }
})

watch(
  () => novelStore.currentProject?.id,
  (projectId, prevId) => {
    if (projectId && projectId !== prevId) {
      refreshCreativeData()
    }
    if (!projectId) {
      creativeNodes.value = []
      evaluationLogs.value = []
    }
  }
)
</script>
