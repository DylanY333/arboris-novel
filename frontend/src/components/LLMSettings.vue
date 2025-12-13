<template>
  <div class="bg-white/70 backdrop-blur-xl rounded-2xl shadow-lg p-8">
    <h2 class="text-2xl font-bold text-gray-800 mb-6">LLM 配置</h2>
    <h5 class="text-1xl font-bold text-gray-800 mb-6">建议使用自己的中转API和KEY</h5>
    <form @submit.prevent="handleSave" class="space-y-6">
      <div>
        <label for="url" class="block text-sm font-medium text-gray-700">API URL</label>
        <div class="relative mt-1">
          <input
            type="text"
            id="url"
            v-model="config.llm_provider_url"
            class="block w-full px-3 py-2 pr-10 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
            placeholder="https://api.example.com/v1"
          >
          <button
            type="button"
            @click="clearApiUrl"
            class="absolute inset-y-0 right-2 flex items-center px-2 text-gray-400 hover:text-gray-600"
            aria-label="清空 API URL"
          >
            <svg class="w-5 h-5" viewBox="0 0 20 20" fill="currentColor">
              <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
            </svg>
          </button>
        </div>
      </div>
      <div>
        <label for="key" class="block text-sm font-medium text-gray-700">API Key</label>
        <div class="relative mt-1">
          <input
            :type="showApiKey ? 'text' : 'password'"
            id="key"
            v-model="config.llm_provider_api_key"
            class="block w-full px-3 py-2 pr-24 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
            placeholder="留空则使用默认Key"
          >
          <button
            type="button"
            @click="clearApiKey"
            class="absolute inset-y-0 right-2 flex items-center px-2 text-gray-400 hover:text-gray-600"
            aria-label="清空 API Key"
          >
            <svg class="w-5 h-5" viewBox="0 0 20 20" fill="currentColor">
              <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
            </svg>
          </button>
          <button
            type="button"
            @click="toggleApiKeyVisibility"
            class="absolute inset-y-0 right-10 flex items-center px-2 text-gray-400 hover:text-gray-600"
            :aria-label="showApiKey ? '隐藏 API Key' : '显示 API Key'"
          >
            <svg v-if="showApiKey" class="w-5 h-5" viewBox="0 0 20 20" fill="currentColor">
              <path d="M10 5c-4.478 0-8.268 2.943-9.542 7C1.732 16.057 5.522 19 10 19s8.268-2.943 9.542-7C18.268 7.943 14.478 5 10 5zm0 10a5 5 0 110-10 5 5 0 010 10z" fill-opacity="0.2" />
              <path d="M10 7a3 3 0 100 6 3 3 0 000-6z" />
            </svg>
            <svg v-else class="w-5 h-5" viewBox="0 0 20 20" fill="currentColor">
              <path fill-rule="evenodd" d="M.458 10C1.732 5.943 5.522 3 10 3s8.268 2.943 9.542 7c-1.274 4.057-5.064 7-9.542 7S1.732 14.057.458 10zm13.707 0a4.167 4.167 0 11-8.334 0 4.167 4.167 0 018.334 0z" clip-rule="evenodd" />
              <path d="M10 8a2 2 0 100 4 2 2 0 000-4z" />
            </svg>
          </button>
        </div>
      </div>
      <div>
        <label for="model" class="block text-sm font-medium text-gray-700">Model</label>
        <div class="relative mt-1">
          <input
            type="text"
            id="model"
            v-model="config.llm_provider_model"
            class="block w-full px-3 py-2 pr-10 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
            placeholder="留空则使用默认模型"
          >
          <button
            type="button"
            @click="clearApiModel"
            class="absolute inset-y-0 right-2 flex items-center px-2 text-gray-400 hover:text-gray-600"
            aria-label="清空模型名称"
          >
            <svg class="w-5 h-5" viewBox="0 0 20 20" fill="currentColor">
              <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
            </svg>
          </button>
        </div>
      </div>
      <div class="border border-gray-200 rounded-2xl p-4 bg-white/60">
        <div class="flex items-center justify-between gap-3 mb-3">
          <div>
            <h3 class="text-lg font-semibold text-gray-800">STT 配置（本地保存）</h3>
            <p class="text-sm text-gray-500">填寫 STT 服務資訊（例如 Whisper HTTP 端點），僅儲存在瀏覽器。</p>
          </div>
          <div class="flex gap-2">
            <button type="button" class="px-3 py-1 text-sm bg-gray-100 rounded-lg" @click="clearStt">清空</button>
            <button type="button" class="px-3 py-1 text-sm bg-indigo-600 text-white rounded-lg" @click="handleSaveStt">保存 STT</button>
          </div>
        </div>
        <div class="grid md:grid-cols-2 gap-4">
          <div>
            <label class="block text-xs font-medium text-gray-600">提供方/標籤</label>
            <input
              v-model="sttConfig.provider"
              type="text"
              class="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
              placeholder="whisper.cpp / whisper-api / 其他"
            >
          </div>
          <div>
            <label class="block text-xs font-medium text-gray-600">模型名稱</label>
            <input
              v-model="sttConfig.model"
              type="text"
              class="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
              placeholder="如 ggml-small / tiny / 本地模型名"
            >
          </div>
          <div class="md:col-span-2">
            <label class="block text-xs font-medium text-gray-600">STT 端點 URL</label>
            <input
              v-model="sttConfig.endpoint"
              type="text"
              class="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
              placeholder="http://localhost:port/transcribe"
            >
          </div>
          <div class="md:col-span-2">
            <label class="block text-xs font-medium text-gray-600">API Key（若需）</label>
            <input
              v-model="sttConfig.api_key"
              type="text"
              class="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
              placeholder="可留空"
            >
          </div>
        </div>
      </div>
      <div class="pt-6 mt-6 border-t border-gray-200 space-y-4">
        <div class="flex flex-col lg:flex-row lg:items-center lg:justify-between gap-3">
          <div>
            <h3 class="text-lg font-semibold text-gray-800">流程節點專用 LLM</h3>
            <p class="text-sm text-gray-500">
              為概念、藍圖、寫作、評審等不同節點指定對應的 LLM（可覆寫模型 / URL / API Key）。
            </p>
          </div>
          <p class="text-xs text-gray-400">
            未填寫則使用上方通用配置
          </p>
        </div>
        <div class="space-y-4">
          <div
            v-for="flowOverride in config.flow_overrides"
            :key="flowOverride.flow"
            class="border border-slate-200 rounded-2xl p-5 bg-white/80 space-y-4"
          >
            <div class="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p class="text-sm font-semibold text-slate-800">
                  {{ getFlowMeta(flowOverride.flow).label }}
                </p>
                <p class="text-xs text-slate-500">
                  {{ getFlowMeta(flowOverride.flow).description }}
                </p>
              </div>
              <button
                type="button"
                class="text-xs text-slate-500 hover:text-slate-700"
                @click="clearFlowOverride(flowOverride.flow)"
              >
                清除
              </button>
            </div>
            <div class="grid md:grid-cols-3 gap-4">
              <div>
                <label class="block text-xs font-medium text-gray-600">提供方</label>
                <input
                  v-model="flowOverride.provider"
                  type="text"
                  class="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                  placeholder="例如 openai / deepseek / custom"
                >
              </div>
              <div>
                <label class="block text-xs font-medium text-gray-600">模型名稱</label>
                <input
                  v-model="flowOverride.model"
                  type="text"
                  class="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                  placeholder="例如 gpt-4o-mini / deepseek-r1"
                >
                <p class="text-[11px] text-gray-400 mt-1" v-if="getFlowMeta(flowOverride.flow).recommended">
                  建議：{{ getFlowMeta(flowOverride.flow).recommended }}
                </p>
              </div>
              <div>
                <label class="block text-xs font-medium text-gray-600">Base URL（可選）</label>
                <input
                  v-model="flowOverride.base_url"
                  type="text"
                  class="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                  placeholder="覆寫該流程的 API URL"
                >
              </div>
            </div>
            <div>
              <label class="block text-xs font-medium text-gray-600">專用 API Key（可選）</label>
              <div class="relative mt-1">
                <input
                  :type="flowOverride.showApiKey ? 'text' : 'password'"
                  v-model="flowOverride.api_key"
                  class="block w-full px-3 py-2 pr-24 border border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                  placeholder="留空沿用通用 API Key"
                >
                <button
                  type="button"
                  class="absolute inset-y-0 right-2 flex items-center px-2 text-gray-400 hover:text-gray-600"
                  aria-label="清空流程 API Key"
                  @click="clearFlowApiKey(flowOverride.flow)"
                >
                  <svg class="w-5 h-5" viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
                  </svg>
                </button>
                <button
                  type="button"
                  class="absolute inset-y-0 right-10 flex items-center px-2 text-gray-400 hover:text-gray-600"
                  :aria-label="flowOverride.showApiKey ? '隱藏流程 API Key' : '顯示流程 API Key'"
                  @click="toggleFlowApiKeyVisibility(flowOverride.flow)"
                >
                  <svg v-if="flowOverride.showApiKey" class="w-5 h-5" viewBox="0 0 20 20" fill="currentColor">
                    <path d="M10 5c-4.478 0-8.268 2.943-9.542 7C1.732 16.057 5.522 19 10 19s8.268-2.943 9.542-7C18.268 7.943 14.478 5 10 5zm0 10a5 5 0 110-10 5 5 0 010 10z" fill-opacity="0.2" />
                    <path d="M10 7a3 3 0 100 6 3 3 0 000-6z" />
                  </svg>
                  <svg v-else class="w-5 h-5" viewBox="0 0 20 20" fill="currentColor">
                    <path fill-rule="evenodd" d="M.458 10C1.732 5.943 5.522 3 10 3s8.268 2.943 9.542 7c-1.274 4.057-5.064 7-9.542 7S1.732 14.057.458 10zm13.707 0a4.167 4.167 0 11-8.334 0 4.167 4.167 0 018.334 0z" clip-rule="evenodd" />
                    <path d="M10 8a2 2 0 100 4 2 2 0 000-4z" />
                  </svg>
                </button>
              </div>
              <p class="text-[11px] text-gray-400 mt-1">可針對敏感流程使用專用 Key，避免與通用 Key 共用限額。</p>
            </div>
          </div>
        </div>
      </div>
      <div class="pt-6 mt-6 border-t border-gray-200">
        <h3 class="text-lg font-semibold text-gray-800 mb-2">嵌入模型配置</h3>
        <p class="text-sm text-gray-500">用于角色、章节等内容的向量化检索。可选常见外部服务，或切换到本地 Ollama / 自定义服务。</p>
      </div>
      <div>
        <label for="embedding-provider" class="block text-sm font-medium text-gray-700">提供方</label>
        <select
          id="embedding-provider"
          v-model="selectedEmbeddingProvider"
          class="block w-full mt-1 px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
        >
          <option
            v-for="option in embeddingOptions"
            :key="option.value"
            :value="option.value"
          >
            {{ option.label }}
          </option>
        </select>
        <p class="mt-1 text-xs text-gray-500">{{ currentEmbeddingDescription }}</p>
      </div>
      <div>
        <label for="embedding-url" class="block text-sm font-medium text-gray-700">嵌入 API URL</label>
        <div class="relative mt-1">
          <input
            type="text"
            id="embedding-url"
            v-model="config.embedding_base_url"
            :disabled="embeddingBaseUrlDisabled"
            class="block w-full px-3 py-2 pr-10 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm disabled:bg-gray-100 disabled:text-gray-400"
            :placeholder="embeddingBaseUrlDisabled ? '使用系统默认配置' : 'https://api.example.com/v1'"
          >
          <button
            type="button"
            @click="clearEmbeddingBaseUrl"
            :disabled="embeddingBaseUrlDisabled"
            class="absolute inset-y-0 right-2 flex items-center px-2 text-gray-400 hover:text-gray-600 disabled:text-gray-300"
            aria-label="清空嵌入 API URL"
          >
            <svg class="w-5 h-5" viewBox="0 0 20 20" fill="currentColor">
              <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
            </svg>
          </button>
        </div>
      </div>
      <div>
        <label for="embedding-key" class="block text-sm font-medium text-gray-700">嵌入 API Key</label>
        <div class="relative mt-1">
          <input
            :type="showEmbeddingKey ? 'text' : 'password'"
            id="embedding-key"
            v-model="config.embedding_api_key"
            :disabled="embeddingApiKeyDisabled"
            class="block w-full px-3 py-2 pr-24 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm disabled:bg-gray-100 disabled:text-gray-400"
            :placeholder="embeddingApiKeyDisabled ? '本地模式无需 API Key' : '留空则使用默认 Key'"
          >
          <button
            type="button"
            @click="clearEmbeddingApiKey"
            :disabled="embeddingApiKeyDisabled"
            class="absolute inset-y-0 right-2 flex items-center px-2 text-gray-400 hover:text-gray-600 disabled:text-gray-300"
            aria-label="清空嵌入 API Key"
          >
            <svg class="w-5 h-5" viewBox="0 0 20 20" fill="currentColor">
              <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
            </svg>
          </button>
          <button
            type="button"
            @click="toggleEmbeddingKeyVisibility"
            :disabled="embeddingApiKeyDisabled"
            class="absolute inset-y-0 right-10 flex items-center px-2 text-gray-400 hover:text-gray-600 disabled:text-gray-300"
            :aria-label="showEmbeddingKey ? '隐藏嵌入 API Key' : '显示嵌入 API Key'"
          >
            <svg v-if="showEmbeddingKey" class="w-5 h-5" viewBox="0 0 20 20" fill="currentColor">
              <path d="M10 5c-4.478 0-8.268 2.943-9.542 7C1.732 16.057 5.522 19 10 19s8.268-2.943 9.542-7C18.268 7.943 14.478 5 10 5zm0 10a5 5 0 110-10 5 5 0 010 10z" fill-opacity="0.2" />
              <path d="M10 7a3 3 0 100 6 3 3 0 000-6z" />
            </svg>
            <svg v-else class="w-5 h-5" viewBox="0 0 20 20" fill="currentColor">
              <path fill-rule="evenodd" d="M.458 10C1.732 5.943 5.522 3 10 3s8.268 2.943 9.542 7c-1.274 4.057-5.064 7-9.542 7S1.732 14.057.458 10zm13.707 0a4.167 4.167 0 11-8.334 0 4.167 4.167 0 018.334 0z" clip-rule="evenodd" />
              <path d="M10 8a2 2 0 100 4 2 2 0 000-4z" />
            </svg>
          </button>
        </div>
      </div>
      <div>
        <label for="embedding-model" class="block text-sm font-medium text-gray-700">嵌入模型名称</label>
        <div class="relative mt-1">
          <input
            type="text"
            id="embedding-model"
            v-model="config.embedding_model"
            :disabled="embeddingBaseUrlDisabled && embeddingApiKeyDisabled && selectedEmbeddingProvider === 'system'"
            class="block w-full px-3 py-2 pr-10 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm disabled:bg-gray-100 disabled:text-gray-400"
            placeholder="例如 text-embedding-3-large / nomic-embed-text:latest"
          >
          <button
            type="button"
            @click="clearEmbeddingModel"
            :disabled="embeddingBaseUrlDisabled && embeddingApiKeyDisabled && selectedEmbeddingProvider === 'system'"
            class="absolute inset-y-0 right-2 flex items-center px-2 text-gray-400 hover:text-gray-600 disabled:text-gray-300"
            aria-label="清空嵌入模型名称"
          >
            <svg class="w-5 h-5" viewBox="0 0 20 20" fill="currentColor">
              <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
            </svg>
          </button>
        </div>
      </div>
      <div class="pt-6 mt-6 border-t border-gray-200">
        <h3 class="text-lg font-semibold text-gray-800 mb-2">重排序配置</h3>
        <p class="text-sm text-gray-500">使用重排序模型可優化檢索結果排序，建議搭配本地 BGE 重排序模型。</p>
      </div>
      <div>
        <label for="rerank-provider" class="block text-sm font-medium text-gray-700">提供方</label>
        <select
          id="rerank-provider"
          v-model="selectedRerankProvider"
          class="block w-full mt-1 px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
        >
          <option
            v-for="option in rerankOptions"
            :key="option.value"
            :value="option.value"
          >
            {{ option.label }}
          </option>
        </select>
        <p class="mt-1 text-xs text-gray-500">{{ currentRerankDescription }}</p>
      </div>
      <div>
        <label for="rerank-model" class="block text-sm font-medium text-gray-700">重排序模型</label>
        <div class="relative mt-1">
          <input
            type="text"
            id="rerank-model"
            v-model="config.rerank_model"
            :disabled="rerankModelDisabled"
            class="block w-full px-3 py-2 pr-10 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm disabled:bg-gray-100 disabled:text-gray-400"
            placeholder="例如 ~/AI/models/bge-reranker-base 或 bge-reranker-base"
          >
          <button
            type="button"
            @click="clearRerankModel"
            :disabled="rerankModelDisabled"
            class="absolute inset-y-0 right-2 flex items-center px-2 text-gray-400 hover:text-gray-600 disabled:text-gray-300"
            aria-label="清空重排序模型"
          >
            <svg class="w-5 h-5" viewBox="0 0 20 20" fill="currentColor">
              <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd" />
            </svg>
          </button>
        </div>
      </div>
      <div class="pt-6 mt-6 border-t border-gray-200 space-y-4">
        <div class="flex flex-wrap items-start justify-between gap-4">
          <div>
            <h3 class="text-lg font-semibold text-gray-800">三模型委員會配置</h3>
            <p class="text-sm text-gray-500">
              委員會會在 Orchestrator / Council 流程中串接三個模型交叉審議，請設定各槽位的模型資訊與投票策略。
            </p>
            <p class="text-xs text-gray-400 mt-1">
              預設槽位：策士（OpenAI GPT-4 系列）、檢察官（Anthropic Claude 3.5）、商業顧問（DeepSeek R1）。
            </p>
          </div>
          <label class="inline-flex items-center gap-2 text-sm text-gray-600">
            <input
              type="checkbox"
              v-model="config.council_config.enabled"
              class="rounded border-gray-300 text-indigo-600 focus:ring-indigo-500"
            >
            <span>啟用三模型委員會</span>
          </label>
        </div>
        <div v-if="config.council_config.enabled" class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-700">投票策略</label>
            <select
              v-model="config.council_config.vote_strategy"
              class="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:outline-none focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
            >
              <option
                v-for="option in COUNCIL_VOTE_OPTIONS"
                :key="option.value"
                :value="option.value"
              >
                {{ option.label }}
              </option>
            </select>
          </div>
          <div class="space-y-4">
            <div
              v-for="model in config.council_config.models"
              :key="model.slot"
              class="border border-gray-200 rounded-xl p-4 bg-white/80 shadow-sm space-y-3"
            >
              <div class="flex items-center justify-between">
                <div>
                  <p class="text-sm font-semibold text-gray-800">
                    {{ model.label || getSlotMeta(model.slot).label }}
                  </p>
                  <p class="text-xs text-gray-500">
                    {{ getSlotMeta(model.slot).description }}
                  </p>
                </div>
                <span class="text-xs text-indigo-600 font-medium">
                  建議供應商：{{ getSlotMeta(model.slot).providerHint.toUpperCase() }}
                </span>
              </div>
              <div class="grid md:grid-cols-2 gap-4">
                <div>
                  <label class="block text-xs font-medium text-gray-600">提供方</label>
                  <input
                    v-model="model.provider"
                    type="text"
                    class="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                    placeholder="openai / deepseek / custom / system"
                  >
                </div>
                <div>
                  <label class="block text-xs font-medium text-gray-600">模型名稱</label>
                  <input
                    v-model="model.model"
                    type="text"
                    class="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                    placeholder="例如 gpt-4o-mini / deepseek-r1"
                  >
                  <p class="text-[11px] text-gray-400 mt-1" v-if="getSlotMeta(model.slot).recommendedModel">
                    建議：{{ getSlotMeta(model.slot).recommendedModel }}
                  </p>
                </div>
                <div>
                  <label class="block text-xs font-medium text-gray-600">Base URL（可選）</label>
                  <input
                    v-model="model.base_url"
                    type="text"
                    class="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                    placeholder="覆寫 API 地址"
                  >
                </div>
                <div class="grid grid-cols-2 gap-3">
                  <div>
                    <label class="block text-xs font-medium text-gray-600">溫度</label>
                    <input
                      v-model.number="model.temperature"
                      type="number"
                      step="0.1"
                      min="0"
                      max="2"
                      class="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                    >
                  </div>
                  <div>
                    <label class="block text-xs font-medium text-gray-600">票權權重</label>
                    <input
                      v-model.number="model.weight"
                      type="number"
                      step="0.1"
                      min="0"
                      class="mt-1 block w-full px-3 py-2 border border-gray-300 rounded-md shadow-sm focus:ring-indigo-500 focus:border-indigo-500 sm:text-sm"
                    >
                  </div>
                </div>
              </div>
            </div>
          </div>
          <p class="text-xs text-gray-500">
            提示：若僅有單一模型可用，可在三個槽位填入不同溫度或策略；未啟用時不會觸發委員會流程。
          </p>
        </div>
        <p v-else class="text-sm text-gray-500">
          未啟用時，Orchestrator 將跳過委員會審議；如需啟動請勾選上方開關並配置 1~3 個模型。
        </p>
      </div>
      <div class="flex flex-col items-end gap-2 pt-4">
        <div class="flex flex-col items-end gap-1 w-full sm:w-auto">
          <p v-if="llmTestMessage" class="text-xs text-right" :class="llmTestSuccess ? 'text-emerald-600' : 'text-rose-500'">
            {{ llmTestMessage }}
          </p>
          <p v-if="embeddingTestMessage" class="text-xs text-right" :class="embeddingTestSuccess ? 'text-emerald-600' : 'text-rose-500'">
            {{ embeddingTestMessage }}
          </p>
        </div>
        <div class="flex flex-wrap justify-end gap-3">
          <button type="button" @click="handleDelete" class="px-4 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 transition-colors">删除配置</button>
          <button type="button" :disabled="isTestingEmbedding" @click="handleEmbeddingTest" class="px-4 py-2 bg-slate-600 text-white rounded-lg hover:bg-slate-700 transition-colors disabled:opacity-60">
            {{ isTestingEmbedding ? '測試嵌入中...' : '測試嵌入連線' }}
          </button>
          <button type="button" :disabled="isTestingLLM" @click="handleLLMTest" class="px-4 py-2 bg-slate-500 text-white rounded-lg hover:bg-slate-600 transition-colors disabled:opacity-60">
            {{ isTestingLLM ? '測試中...' : '測試LLM連線' }}
          </button>
          <button type="submit" class="px-4 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors">保存</button>
        </div>
      </div>
    </form>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue';
import { useStorage } from '@vueuse/core';
import {
  getLLMConfig,
  createOrUpdateLLMConfig,
  deleteLLMConfig,
  testLLMConfig,
  testEmbeddingConfig,
  type LLMConfigCreate,
  type CouncilConfig,
  type CouncilModelConfig,
  type CouncilVoteStrategy,
  type FlowLLMOverride,
} from '@/api/llm';

type EmbeddingProviderValue = 'system' | 'bge_local' | 'openai' | 'deepseek' | 'gemini' | 'moonshot' | 'siliconflow' | 'ollama' | 'custom';
type RerankProviderValue = 'system' | 'local_bge';

interface EmbeddingOption {
  value: EmbeddingProviderValue;
  label: string;
  description: string;
  defaultUrl?: string;
  defaultModel?: string;
  disableApiKey?: boolean;
}

interface RerankOption {
  value: RerankProviderValue;
  label: string;
  description: string;
  defaultModel?: string;
}

type CouncilModelSlot = {
  slot: string;
  label: string;
  description: string;
  providerHint: string;
  recommendedModel?: string;
};

type FlowOverrideForm = FlowLLMOverride & {
  provider?: string | null;
  base_url?: string | null;
  model?: string | null;
  api_key?: string | null;
  showApiKey?: boolean;
};

type LLMFormState = LLMConfigCreate & {
  council_config: CouncilConfig;
  flow_overrides: FlowOverrideForm[];
};

const COUNCIL_MODEL_SLOTS: CouncilModelSlot[] = [
  {
    slot: 'strategist',
    label: '策士 · 主持人 (OpenAI)',
    description: '負責綜合上下文並提出初版提案，建議使用 GPT-4o / GPT-4.1 系列。',
    providerHint: 'openai',
    recommendedModel: 'gpt-4o-mini',
  },
  {
    slot: 'prosecutor',
    label: '檢察官 · 批判者 (Anthropic)',
    description: '專注邏輯審稿與倫理檢查，建議使用 Claude 3.5 Sonnet 等模型。',
    providerHint: 'anthropic',
    recommendedModel: 'claude-3-5-sonnet-20241022',
  },
  {
    slot: 'commercial',
    label: '商業顧問 (DeepSeek)',
    description: '模擬商業編輯 / 市場導向決策，建議使用 DeepSeek-R1 / R1-Zero。',
    providerHint: 'deepseek',
    recommendedModel: 'deepseek-r1',
  },
];

const COUNCIL_SLOT_ALIASES: Record<string, string> = {
  strategist: 'strategist',
  alpha: 'strategist',
  lead: 'strategist',
  prosecutor: 'prosecutor',
  beta: 'prosecutor',
  critic: 'prosecutor',
  commercial: 'commercial',
  gamma: 'commercial',
  advisor: 'commercial',
};

const COUNCIL_VOTE_OPTIONS: { value: CouncilVoteStrategy; label: string }[] = [
  { value: 'two_thirds', label: '2/3 通過（推薦）' },
  { value: 'majority', label: '多數決' },
  { value: 'consensus', label: '一致通過' },
];

const councilSlotMetaMap = new Map(COUNCIL_MODEL_SLOTS.map((item) => [item.slot, item]));
const FALLBACK_SLOT_META: CouncilModelSlot = {
  slot: 'custom',
  label: '自訂模型',
  description: '未指定槽位的自訂委員。',
  providerHint: 'system',
};

const normalizeSlotKey = (slot?: string | null) => {
  if (!slot) return null;
  const key = slot.trim().toLowerCase();
  return COUNCIL_SLOT_ALIASES[key] || key || null;
};

const getSlotMeta = (slot: string) => councilSlotMetaMap.get(slot) ?? FALLBACK_SLOT_META;

type FlowMeta = {
  key: FlowLLMOverride['flow'];
  label: string;
  description: string;
  recommended?: string;
};

const FLOW_META_FALLBACK: FlowMeta = {
  key: 'concept',
  label: '概念 / 靈感',
  description: 'Concept Converse / Inspiration Hub',
};

const LLM_FLOW_OPTIONS: FlowMeta[] = [
  { key: 'concept', label: '概念 / 靈感', description: 'Inspiration Mode / Concept 對話', recommended: 'gpt-4o-mini' },
  { key: 'blueprint', label: '藍圖生成', description: 'Screenwriting Blueprint', recommended: 'gpt-4.1' },
  { key: 'outline', label: '章節大綱', description: 'Outline / 結構控制', recommended: 'gpt-4o-mini' },
  { key: 'writing', label: '章節寫作', description: 'Writer Engine 主要流程', recommended: 'deepseek-r1' },
  { key: 'evaluation', label: '章節評審', description: 'Evaluation Bench / 模型委員會前置', recommended: 'claude-3-5-sonnet' },
  { key: 'extraction', label: '拆解 / 摘要', description: 'Novel Extraction / Summary', recommended: 'gpt-4o-mini' },
  { key: 'inspiration', label: 'Inspiration Engine', description: 'v1.3 靈感草案', recommended: 'gpt-4o-mini' },
  { key: 'assistant', label: 'Chat Assistant', description: '自然語言任務助手', recommended: 'gpt-4o-mini' },
  { key: 'council', label: 'Model Council', description: '委員會流程預提示', recommended: 'claude-3-5-sonnet' },
];

const flowMetaMap = new Map(LLM_FLOW_OPTIONS.map((meta) => [meta.key, meta]));
const getFlowMeta = (flow: FlowLLMOverride['flow']) => flowMetaMap.get(flow) ?? FLOW_META_FALLBACK;

const FLOW_OVERRIDE_DEFAULTS: Record<FlowLLMOverride['flow'], { provider?: string; base_url: string; model: string }> = {
  concept: {
    provider: 'siliconflow',
    base_url: 'https://api.siliconflow.cn/v1/chat/completions',
    model: 'gpt-4o-mini',
  },
  blueprint: {
    provider: 'openai',
    base_url: 'https://api.openai.com/v1/chat/completions',
    model: 'gpt-4.1-mini',
  },
  outline: {
    provider: 'siliconflow',
    base_url: 'https://api.siliconflow.cn/v1/chat/completions',
    model: 'gpt-4o-mini',
  },
  writing: {
    provider: 'siliconflow',
    base_url: 'https://api.siliconflow.cn/v1/chat/completions',
    model: 'deepseek-r1',
  },
  evaluation: {
    provider: 'anthropic',
    base_url: 'https://api.anthropic.com/v1/messages',
    model: 'claude-3-5-sonnet',
  },
  extraction: {
    provider: 'siliconflow',
    base_url: 'https://api.siliconflow.cn/v1/chat/completions',
    model: 'gpt-4o-mini',
  },
  inspiration: {
    provider: 'volcengine',
    base_url: 'https://ark.cn-beijing.volces.com/api/v3/chat/completions',
    model: 'ep-doubao-pro-32k',
  },
  assistant: {
    provider: 'openrouter',
    base_url: 'https://openrouter.ai/api/v1/chat/completions',
    model: 'gpt-4o-mini',
  },
  council: {
    provider: 'dashscope',
    base_url: 'https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions',
    model: 'qwen-max',
  },
};

const embeddingOptions: EmbeddingOption[] = [
  {
    value: 'system',
    label: '跟随系统默认',
    description: '沿用管理员在系统设置中的嵌入模型配置。',
  },
  {
    value: 'bge_local',
    label: '本地 BGE (推荐)',
    description: '使用本地部署的 bge-small-zh-v1.5 模型，离线环境也可用。',
    defaultModel: 'bge-small-zh-v1.5',
    disableApiKey: true,
  },
  {
    value: 'openai',
    label: 'OpenAI / Azure 兼容',
    description: 'OpenAI 官方或兼容接口（Azure、DeepInfra 等）。',
    defaultUrl: 'https://api.openai.com/v1',
    defaultModel: 'text-embedding-3-large',
  },
  {
    value: 'deepseek',
    label: 'DeepSeek',
    description: 'DeepSeek 官方 API。',
    defaultUrl: 'https://api.deepseek.com',
    defaultModel: 'deepseek-embedding',
  },
  {
    value: 'gemini',
    label: 'Google Gemini',
    description: 'Google Generative Language API。',
    defaultUrl: 'https://generativelanguage.googleapis.com/v1beta',
    defaultModel: 'text-embedding-004',
  },
  {
    value: 'moonshot',
    label: 'Moonshot (Kimi)',
    description: 'Moonshot API（kimi 开放平台）。',
    defaultUrl: 'https://api.moonshot.cn/v1',
    defaultModel: 'moonshot-v1-embedding',
  },
  {
    value: 'siliconflow',
    label: 'SiliconFlow',
    description: 'SiliconFlow 多模型向量服務。',
    defaultUrl: 'https://api.siliconflow.cn/v1',
    defaultModel: 'BAAI/bge-m3',
  },
  {
    value: 'ollama',
    label: 'Ollama (本地)',
    description: '调用本地部署的 Ollama 服务，无需网络请求。',
    defaultUrl: 'http://localhost:11434',
    defaultModel: 'nomic-embed-text:latest',
    disableApiKey: true,
  },
  {
    value: 'custom',
    label: '自定义',
    description: '手动填写服务地址、API Key 与模型名称。',
  },
];

const rerankOptions: RerankOption[] = [
  {
    value: 'local_bge',
    label: '本地 BGE 重排序 (推荐)',
    description: '使用本地 BGE-Reranker 模型提升检索结果相关性。',
    defaultModel: 'bge-reranker-base',
  },
  {
    value: 'system',
    label: '跟随系统默认',
    description: '不覆盖系统环境配置，使用全局默认设置。',
  },
];

const buildDefaultCouncilConfig = (): CouncilConfig => ({
  enabled: false,
  vote_strategy: 'two_thirds',
  models: COUNCIL_MODEL_SLOTS.map(({ slot, label, providerHint }) => ({
    slot,
    label,
    provider: providerHint,
    base_url: '',
    model: '',
    temperature: 0.3,
    weight: 1,
  })),
});

const mergeCouncilConfig = (incoming?: CouncilConfig | null): CouncilConfig => {
  const base = buildDefaultCouncilConfig();
  if (!incoming) {
    return base;
  }
  base.enabled = Boolean(incoming.enabled);
  base.vote_strategy = (incoming.vote_strategy as CouncilVoteStrategy) || base.vote_strategy;
  const map = new Map<string, CouncilModelConfig>();
  (incoming.models || []).forEach((model) => {
    const normalizedSlot = normalizeSlotKey(model.slot);
    if (normalizedSlot) {
      map.set(normalizedSlot, { ...model, slot: normalizedSlot });
    }
  });
  base.models = COUNCIL_MODEL_SLOTS.map(({ slot, label, providerHint }) => {
    const original = map.get(slot);
    return {
      slot,
      label: original?.label ?? label,
      provider: original?.provider ?? providerHint ?? 'system',
      base_url: original?.base_url ?? '',
      model: original?.model ?? '',
      temperature: typeof original?.temperature === 'number' ? original?.temperature : 0.3,
      weight: typeof original?.weight === 'number' ? original?.weight : 1,
    };
  });
  return base;
};

const buildDefaultFlowOverrides = (): FlowOverrideForm[] =>
  LLM_FLOW_OPTIONS.map((meta) => ({
    flow: meta.key,
    provider: FLOW_OVERRIDE_DEFAULTS[meta.key]?.provider ?? '',
    base_url: FLOW_OVERRIDE_DEFAULTS[meta.key]?.base_url ?? '',
    model: FLOW_OVERRIDE_DEFAULTS[meta.key]?.model ?? '',
    api_key: '',
    showApiKey: false,
  }));

const mergeFlowOverrides = (incoming?: FlowLLMOverride[] | null): FlowOverrideForm[] => {
  const defaults = buildDefaultFlowOverrides();
  if (!incoming?.length) {
    return defaults;
  }
  const map = new Map(incoming.filter(Boolean).map((item) => [item.flow, item]));
  return defaults.map((item) => {
    const override = map.get(item.flow);
    return {
      flow: item.flow,
      provider: override?.provider ?? '',
      base_url: override?.base_url ?? '',
      model: override?.model ?? '',
      api_key: override?.api_key ?? '',
      showApiKey: false,
    };
  });
};

const createDefaultFormState = (): LLMFormState => ({
  llm_provider_url: 'https://api.siliconflow.cn/v1/chat/completions',
  llm_provider_api_key: '',
  llm_provider_model: 'deepseek-r1',
  embedding_provider: 'bge_local',
  embedding_base_url: '',
  embedding_api_key: '',
  embedding_model: 'bge-small-zh-v1.5',
  rerank_provider: 'local_bge',
  rerank_model: 'bge-reranker-base',
  council_config: buildDefaultCouncilConfig(),
  flow_overrides: buildDefaultFlowOverrides(),
});

const config = ref<LLMFormState>(createDefaultFormState());
const sttConfig = useStorage('stt-config', {
  provider: '',
  endpoint: '',
  api_key: '',
  model: '',
});

const selectedEmbeddingProvider = ref<EmbeddingProviderValue>('bge_local');
const selectedRerankProvider = ref<RerankProviderValue>('local_bge');
const showApiKey = ref(false);
const showEmbeddingKey = ref(false);
const isTestingLLM = ref(false);
const llmTestMessage = ref('');
const llmTestSuccess = ref(false);
const isTestingEmbedding = ref(false);
const embeddingTestMessage = ref('');
const embeddingTestSuccess = ref(false);

const currentEmbeddingOption = computed(() => embeddingOptions.find(option => option.value === selectedEmbeddingProvider.value));
const currentEmbeddingDescription = computed(() => currentEmbeddingOption.value?.description ?? '');
const currentRerankOption = computed(() => rerankOptions.find(option => option.value === selectedRerankProvider.value));
const currentRerankDescription = computed(() => currentRerankOption.value?.description ?? '');
const embeddingBaseUrlDisabled = computed(() => selectedEmbeddingProvider.value === 'system' || selectedEmbeddingProvider.value === 'bge_local');
const embeddingApiKeyDisabled = computed(() => selectedEmbeddingProvider.value === 'ollama' || selectedEmbeddingProvider.value === 'system' || selectedEmbeddingProvider.value === 'bge_local');
const rerankModelDisabled = computed(() => selectedRerankProvider.value !== 'local_bge');

const applyEmbeddingPreset = (
  next: EmbeddingProviderValue,
  prev?: EmbeddingProviderValue,
  options: { skipDefaults?: boolean } = {},
) => {
  const skipDefaults = options.skipDefaults ?? false;
  if (next === 'system') {
    config.value.embedding_provider = null;
    if (!skipDefaults) {
      config.value.embedding_base_url = '';
      config.value.embedding_api_key = '';
      config.value.embedding_model = '';
    }
    return;
  }

  if (next === 'custom') {
    config.value.embedding_provider = config.value.embedding_provider && config.value.embedding_provider !== 'system'
      ? config.value.embedding_provider
      : 'custom';
    return;
  }

  if (next === 'bge_local') {
    config.value.embedding_provider = 'bge_local';
    if (!skipDefaults) {
      config.value.embedding_base_url = '';
      config.value.embedding_api_key = '';
      config.value.embedding_model = config.value.embedding_model || 'bge-small-zh-v1.5';
    }
    return;
  }

  config.value.embedding_provider = next;
  const preset = embeddingOptions.find(option => option.value === next);
  if (!preset) {
    return;
  }
  if (!skipDefaults) {
    if (preset.defaultUrl && (!config.value.embedding_base_url || prev !== next)) {
      config.value.embedding_base_url = preset.defaultUrl;
    }
    if (preset.defaultModel && (!config.value.embedding_model || prev !== next)) {
      config.value.embedding_model = preset.defaultModel;
    }
  }
  if (preset.disableApiKey) {
    config.value.embedding_api_key = '';
  }
};

watch(selectedEmbeddingProvider, (next, prev) => {
  applyEmbeddingPreset(next, prev);
  embeddingTestMessage.value = '';
  embeddingTestSuccess.value = false;
  isTestingEmbedding.value = false;
});

watch(selectedRerankProvider, (next) => {
  if (next === 'local_bge' && (!config.value.rerank_model || config.value.rerank_model === '')) {
    config.value.rerank_model = 'bge-reranker-base';
  }
  if (next === 'system') {
    config.value.rerank_model = '';
  }
});

onMounted(async () => {
  const existingConfig = await getLLMConfig();
  if (existingConfig) {
    config.value = {
      llm_provider_url: existingConfig.llm_provider_url || '',
      llm_provider_api_key: existingConfig.llm_provider_api_key || '',
      llm_provider_model: existingConfig.llm_provider_model || '',
      embedding_provider: existingConfig.embedding_provider || null,
      embedding_base_url: existingConfig.embedding_base_url || '',
      embedding_api_key: existingConfig.embedding_api_key || '',
      embedding_model: existingConfig.embedding_model || (existingConfig.embedding_provider === 'bge_local' ? 'bge-small-zh-v1.5' : ''),
      rerank_provider: existingConfig.rerank_provider || null,
      rerank_model: existingConfig.rerank_model || (existingConfig.rerank_provider === 'local_bge' ? 'bge-reranker-base' : ''),
      council_config: mergeCouncilConfig(existingConfig.council_config),
      flow_overrides: mergeFlowOverrides(existingConfig.flow_overrides),
    };
    const rawProvider = (existingConfig.embedding_provider ?? 'system') as EmbeddingProviderValue | string;
    const matched = embeddingOptions.find(option => option.value === rawProvider);
    if (matched) {
      selectedEmbeddingProvider.value = matched.value;
    } else if (existingConfig.embedding_provider) {
      selectedEmbeddingProvider.value = 'custom';
      config.value.embedding_provider = existingConfig.embedding_provider;
    } else {
      selectedEmbeddingProvider.value = 'bge_local';
    }
    applyEmbeddingPreset(selectedEmbeddingProvider.value, undefined, { skipDefaults: true });

  const rawRerank = (existingConfig.rerank_provider ?? 'system') as RerankProviderValue | string;
  if (rawRerank === 'local_bge') {
    selectedRerankProvider.value = 'local_bge';
    if (!config.value.rerank_model) {
      config.value.rerank_model = 'bge-reranker-base';
    }
  } else {
    selectedRerankProvider.value = 'system';
    config.value.rerank_model = '';
  }
  } else {
    config.value = createDefaultFormState();
    selectedEmbeddingProvider.value = 'bge_local';
    applyEmbeddingPreset('bge_local', undefined, { skipDefaults: true });
    selectedRerankProvider.value = 'local_bge';
  }

  if (!sttConfig.value) {
    sttConfig.value = {
      provider: '',
      endpoint: '',
      api_key: '',
      model: '',
    };
  }
});

const normalizeString = (value: string | null | undefined) => {
  if (value === null || value === undefined) {
    return null;
  }
  const trimmed = value.trim();
  return trimmed ? trimmed : null;
};

const serializeCouncilConfig = (value: CouncilConfig | null | undefined): CouncilConfig | null => {
  if (!value) {
    return null;
  }
  const normalizedModels: CouncilModelConfig[] = [];
  for (const model of value.models || []) {
    const slotKey = normalizeSlotKey(model.slot);
    if (!slotKey) {
      continue;
    }
    normalizedModels.push({
      slot: slotKey,
      label: normalizeString(model.label ?? '') ?? undefined,
      provider: normalizeString(model.provider ?? '') ?? null,
      base_url: normalizeString(model.base_url ?? '') ?? null,
      model: normalizeString(model.model ?? '') ?? null,
      temperature: typeof model.temperature === 'number' ? Number(model.temperature) : null,
      weight: typeof model.weight === 'number' ? Number(model.weight) : null,
    });
  }

  const hasActiveModel = normalizedModels.some(
    (model) => Boolean(model.model) || Boolean(model.provider) || Boolean(model.base_url),
  );

  if (!value.enabled && !hasActiveModel) {
    return null;
  }

  return {
    enabled: value.enabled,
    vote_strategy: (value.vote_strategy as CouncilVoteStrategy) || 'two_thirds',
    models: normalizedModels,
  };
};

const serializeFlowOverrides = (value: FlowOverrideForm[] | null | undefined): FlowLLMOverride[] | null => {
  if (!value || !value.length) {
    return null;
  }
  const serialized = value
    .map((item) => ({
      flow: item.flow,
      provider: normalizeString(item.provider ?? '') ?? null,
      base_url: normalizeString(item.base_url ?? '') ?? null,
      model: normalizeString(item.model ?? '') ?? null,
      api_key: normalizeString(item.api_key ?? '') ?? null,
    }))
    .filter((entry) => entry.provider || entry.base_url || entry.model || entry.api_key);
  return serialized.length ? serialized : null;
};

const buildPayload = (): LLMConfigCreate => {
  const payload: LLMConfigCreate = {
    llm_provider_url: normalizeString(config.value.llm_provider_url),
    llm_provider_api_key: normalizeString(config.value.llm_provider_api_key),
    llm_provider_model: normalizeString(config.value.llm_provider_model),
  };

  if (selectedEmbeddingProvider.value === 'system') {
    payload.embedding_provider = 'system';
    payload.embedding_base_url = null;
    payload.embedding_api_key = null;
    payload.embedding_model = null;
  } else {
    payload.embedding_provider = config.value.embedding_provider ?? selectedEmbeddingProvider.value;
    payload.embedding_base_url = normalizeString(config.value.embedding_base_url);
    payload.embedding_api_key = embeddingApiKeyDisabled.value ? null : normalizeString(config.value.embedding_api_key);
    payload.embedding_model = normalizeString(config.value.embedding_model);
  }

  if (selectedRerankProvider.value === 'system') {
    payload.rerank_provider = 'system';
    payload.rerank_model = null;
  } else {
    payload.rerank_provider = selectedRerankProvider.value;
    payload.rerank_model = normalizeString(config.value.rerank_model);
  }

  payload.council_config = serializeCouncilConfig(config.value.council_config);
  payload.flow_overrides = serializeFlowOverrides(config.value.flow_overrides);

  return payload;
};

const handleSave = async () => {
  const payload = buildPayload();
  await createOrUpdateLLMConfig(payload);
  alert('设置已保存！');
  llmTestMessage.value = '';
  embeddingTestMessage.value = '';
};

const handleSaveStt = () => {
  sttConfig.value = { ...sttConfig.value };
  alert('STT 配置已保存（僅儲存在本地瀏覽器）');
};

const clearStt = () => {
  sttConfig.value = {
    provider: '',
    endpoint: '',
    api_key: '',
    model: '',
  };
  alert('STT 配置已清空');
};

const handleDelete = async () => {
  if (confirm('确定要删除您的自定义LLM配置吗？删除后将恢复为默认配置。')) {
    await deleteLLMConfig();
    config.value = createDefaultFormState();
    selectedEmbeddingProvider.value = 'bge_local';
    selectedRerankProvider.value = 'local_bge';
    applyEmbeddingPreset('bge_local', undefined, { skipDefaults: true });
    showEmbeddingKey.value = false;
    llmTestMessage.value = '';
    embeddingTestMessage.value = '';
    llmTestSuccess.value = false;
    embeddingTestSuccess.value = false;
    alert('配置已删除！');
  }
};

const handleLLMTest = async () => {
  isTestingLLM.value = true;
  llmTestMessage.value = '';
  llmTestSuccess.value = false;
  try {
    const payload = buildPayload();
    const result = await testLLMConfig(payload);
    llmTestSuccess.value = true;
    const preview = result.preview && result.preview.trim() ? ` 回應：「${result.preview.trim()}」` : '';
    llmTestMessage.value = `LLM 連線成功，模型 ${result.model || '未知'}${preview}`;
  } catch (error) {
    llmTestSuccess.value = false;
    llmTestMessage.value = error instanceof Error ? error.message : '連線測試失敗';
  } finally {
    isTestingLLM.value = false;
  }
};

const handleEmbeddingTest = async () => {
  isTestingEmbedding.value = true;
  embeddingTestMessage.value = '';
  embeddingTestSuccess.value = false;
  try {
    const payload = buildPayload();
    const result = await testEmbeddingConfig(payload);
    embeddingTestSuccess.value = true;
    const dimensionText = typeof result.dimension === 'number' ? `，向量維度 ${result.dimension}` : '';
    embeddingTestMessage.value = `嵌入模型連線成功，提供方 ${result.provider || '未知'} / 模型 ${result.model || '未知'}${dimensionText}`;
  } catch (error) {
    embeddingTestSuccess.value = false;
    embeddingTestMessage.value = error instanceof Error ? error.message : '嵌入模型測試失敗';
  } finally {
    isTestingEmbedding.value = false;
  }
};

const toggleApiKeyVisibility = () => {
  showApiKey.value = !showApiKey.value;
};

const clearApiKey = () => {
  config.value.llm_provider_api_key = '';
};

const clearApiUrl = () => {
  config.value.llm_provider_url = '';
};

const clearApiModel = () => {
  config.value.llm_provider_model = '';
};

const toggleEmbeddingKeyVisibility = () => {
  showEmbeddingKey.value = !showEmbeddingKey.value;
};

const clearEmbeddingApiKey = () => {
  config.value.embedding_api_key = '';
};

const clearEmbeddingBaseUrl = () => {
  config.value.embedding_base_url = '';
};

const clearEmbeddingModel = () => {
  config.value.embedding_model = '';
};

const clearRerankModel = () => {
  config.value.rerank_model = '';
};

const clearFlowOverride = (flow: FlowLLMOverride['flow']) => {
  if (!config.value.flow_overrides) {
    return;
  }
  const index = (config.value.flow_overrides as FlowOverrideForm[]).findIndex((entry) => entry.flow === flow);
  if (index >= 0) {
    config.value.flow_overrides[index] = {
      flow,
      provider: '',
      base_url: '',
      model: '',
      api_key: '',
      showApiKey: false,
    };
  }
};

const toggleFlowApiKeyVisibility = (flow: FlowLLMOverride['flow']) => {
  const list = config.value.flow_overrides as FlowOverrideForm[] | undefined;
  const target = list?.find((entry) => entry.flow === flow);
  if (target) target.showApiKey = !target.showApiKey;
};

const clearFlowApiKey = (flow: FlowLLMOverride['flow']) => {
  const list = config.value.flow_overrides as FlowOverrideForm[] | undefined;
  const target = list?.find((entry) => entry.flow === flow);
  if (target) target.api_key = '';
};
</script>
