<template>
  <div class="page">
    <div class="header">
      <div>
        <h1 class="title">Story Engine</h1>
        <p class="subtitle">大纲 / 章节 / 润色 / 世界构建 / 灵感 / 评估的一站式入口。</p>
      </div>
      <button class="mic-btn" @click="handleVoiceClick">🎤</button>
    </div>

    <div class="tabs">
      <button
        v-for="tab in tabs"
        :key="tab"
        :class="['tab-btn', { active: currentTab === tab }]"
        @click="currentTab = tab"
      >
        {{ tab }}
      </button>
    </div>

    <div class="grid">
      <section v-if="currentTab !== 'Debug'" class="panel">
        <h3>参数设置</h3>
        <div v-if="isCurrentTabLoading" class="info info-loading">正在生成 {{ currentTab }}...</div>
        <div v-if="store.lastError" class="info info-error">错误：{{ store.lastError }}</div>
        <div class="form">
          <label class="field">
            <span>项目 ID</span>
            <input v-model="form.projectId" type="text" placeholder="project-id" />
          </label>
          <label class="field" v-if="currentTab !== 'Outline'">
            <span>小说 ID</span>
            <input v-model="form.novelId" type="text" placeholder="novel-id" />
          </label>
          <label class="field" v-if="currentTab === 'Outline'">
            <span>Idea / Brief</span>
            <textarea v-model="form.idea" rows="3" placeholder="输入故事想法"></textarea>
          </label>
          <label class="field" v-else>
            <span>章节简介 / 上下文</span>
            <textarea v-model="form.chapterBrief" rows="3" placeholder="输入章节简介或上文摘要"></textarea>
          </label>
          <div class="field-row">
            <label class="field flex-1">
              <span>目标语言</span>
              <input v-model="form.targetLang" type="text" placeholder="zh-CN" />
            </label>
            <label class="field flex-1">
              <span>语气</span>
              <input v-model="form.tone" type="text" placeholder="serious / light" />
            </label>
          </div>
          <div class="field-row">
            <label class="field flex-1">
              <span>长度</span>
              <input v-model="form.length" type="text" placeholder="short / medium / long" />
            </label>
            <label class="field flex-1">
              <span>是否使用 RAG</span>
              <select v-model="form.useRag">
                <option :value="true">是</option>
                <option :value="false">否</option>
              </select>
            </label>
            <label class="field flex-1">
              <span>RAG Top K</span>
              <input v-model.number="form.ragTopK" type="number" min="1" placeholder="5" />
            </label>
          </div>
          <div class="generation-panel">
            <div class="generation-panel__header">
              <div>
                <p class="generation-panel__title">Generation Panel v1</p>
                <p class="generation-panel__subtitle">模型 / temperature / top_p / max_tokens 預設可複用。</p>
              </div>
              <div class="preset-chips">
                <button
                  v-for="preset in presetOptions"
                  :key="preset.key"
                  class="chip-btn"
                  :class="{ active: preset.key === activeGenerationPreset }"
                  type="button"
                  @click="onApplyPreset(preset.key)"
                >
                  <span class="chip-title">{{ preset.name }}</span>
                  <span class="chip-desc">{{ preset.description }}</span>
                </button>
              </div>
            </div>
            <div class="generation-grid">
              <label class="field">
                <span>模型</span>
                <input
                  :value="generationSettings.model || ''"
                  list="story-gen-models"
                  placeholder="gpt-4o-mini"
                  @input="onModelInput(($event.target as HTMLInputElement).value)"
                />
                <datalist id="story-gen-models">
                  <option v-for="model in modelOptions" :key="model" :value="model" />
                </datalist>
                <p class="hint">可輸入自定義模型名稱，與後端預設相容。</p>
              </label>
              <div class="slider-field">
                <div class="slider-head">
                  <span>Temperature</span>
                  <span class="slider-value">{{ generationSettings.temperature?.toFixed(2) }}</span>
                </div>
                <div class="slider-control">
                  <input
                    type="range"
                    min="0"
                    max="1.2"
                    step="0.01"
                    :value="generationSettings.temperature ?? 0"
                    @input="onTemperatureChange(parseFloat(($event.target as HTMLInputElement).value))"
                  />
                  <input
                    type="number"
                    min="0"
                    max="1.2"
                    step="0.01"
                    :value="generationSettings.temperature ?? ''"
                    @input="onTemperatureChange(parseFloat(($event.target as HTMLInputElement).value))"
                  />
                </div>
              </div>
              <div class="slider-field">
                <div class="slider-head">
                  <span>Top P</span>
                  <span class="slider-value">{{ generationSettings.top_p?.toFixed(2) }}</span>
                </div>
                <div class="slider-control">
                  <input
                    type="range"
                    min="0"
                    max="1"
                    step="0.01"
                    :value="generationSettings.top_p ?? 0"
                    @input="onTopPChange(parseFloat(($event.target as HTMLInputElement).value))"
                  />
                  <input
                    type="number"
                    min="0"
                    max="1"
                    step="0.01"
                    :value="generationSettings.top_p ?? ''"
                    @input="onTopPChange(parseFloat(($event.target as HTMLInputElement).value))"
                  />
                </div>
              </div>
              <label class="field">
                <span>Max Tokens</span>
                <input
                  type="number"
                  min="256"
                  step="50"
                  :value="generationSettings.max_tokens ?? ''"
                  placeholder="1500"
                  @input="onMaxTokensChange(parseInt(($event.target as HTMLInputElement).value, 10))"
                />
                <p class="hint">留空則由後端決定最大輸出長度。</p>
              </label>
            </div>
            <p class="hint">當前預設：{{ activePresetLabel }}</p>
          </div>
          <div class="context-card">
            <div class="context-card__header">
              <div>
                <p class="context-card__title">角色上下文</p>
                <p class="context-card__subtitle">當前角色：{{ selectedCharacterLabel }}</p>
              </div>
              <div class="context-card__actions">
                <button class="secondary-btn" @click="openCharacterPicker">選擇角色</button>
                <button class="secondary-btn" :disabled="!hasCharacterContext" @click="clearCharacterContext">
                  清除
                </button>
              </div>
            </div>
            <p v-if="characterStore.loadingContext" class="info info-loading">正在載入角色上下文…</p>
            <p v-else-if="characterContextError || characterStore.contextError" class="info info-error">
              {{ characterContextError || characterStore.contextError }}
            </p>
            <div class="flex flex-wrap gap-2">
              <span
                v-for="char in store.selectedCharacters"
                :key="char.id"
                class="inline-flex items-center gap-1 px-2 py-1 rounded-full bg-indigo-50 text-indigo-700 text-xs border border-indigo-100"
              >
                {{ char.name || char.id }}
                <button class="text-slate-500 hover:text-red-500" @click="store.removeSelectedCharacter(char.id)">×</button>
              </span>
            </div>
            <p class="text-xs text-gray-500">最多可選 3 位角色</p>
            <p v-if="!hasCharacterContext" class="hint">尚未為本次寫作選擇任何角色上下文</p>
            <div v-else class="context-snippet">
              <p class="snippet-text">{{ characterContextSnippet }}</p>
              <button class="secondary-btn" @click="showFullCharacterContext = !showFullCharacterContext">
                {{ showFullCharacterContext ? '收起全文' : '展開全文' }}
              </button>
              <pre v-if="showFullCharacterContext" class="full-context">{{ mergedCharacterContext }}</pre>
            </div>
          </div>
          <button class="primary-btn" @click="handleGenerate">
            生成 {{ currentTab }}
          </button>
          <p class="hint">TODO: 未来加入 RAG/Worldbook/TOON 组合后的真实生成。</p>
        </div>

        <div class="debug-toggle">
          <button class="secondary-btn" @click="showDebugContext = !showDebugContext">
            {{ showDebugContext ? '收起 Debug 上下文' : '顯示 Debug 上下文' }}
          </button>
        </div>
        <div v-if="showDebugContext" class="debug-panel">
          <h4 class="text-sm font-semibold text-gray-800">角色小隊資訊</h4>
          <div v-if="store.selectedCharacters.length" class="space-y-2">
            <div class="debug-table">
              <div class="debug-table__row debug-table__head">
                <span>ID</span>
                <span>名稱</span>
                <span>上下文</span>
              </div>
              <div v-for="char in store.selectedCharacters" :key="char.id" class="debug-table__row">
                <span>{{ char.id }}</span>
                <span>{{ char.name || '未命名' }}</span>
                <span>{{ char.context ? '✅' : '—' }}</span>
              </div>
            </div>
            <p class="snippet-text text-xs text-gray-600">合併上下文摘要：</p>
            <p class="snippet-text text-xs text-gray-700">{{ debugMergedContextSnippet || '—' }}</p>
            <button class="secondary-btn" @click="showDebugMergedContext = !showDebugMergedContext">
              {{ showDebugMergedContext ? '收起全文' : '展開全文' }}
            </button>
            <pre v-if="showDebugMergedContext" class="full-context text-xs">{{ mergedCharacterContext }}</pre>
          </div>
          <div v-else class="hint text-xs">尚未選擇角色。</div>

          <div v-if="legacyModeActive" class="legacy-block">
            <p class="text-sm font-semibold text-gray-800">單一角色上下文（相容）</p>
            <p class="text-xs text-gray-600">ID：{{ store.selectedCharacterId || '—' }} · 名稱：{{ store.selectedCharacterName || '—' }}</p>
            <p class="snippet-text text-xs text-gray-700">{{ legacyContextSnippet || '—' }}</p>
            <button
              v-if="store.selectedCharacterContext"
              class="secondary-btn"
              @click="showLegacyFullContext = !showLegacyFullContext"
            >
              {{ showLegacyFullContext ? '收起全文' : '展開全文' }}
            </button>
            <pre v-if="showLegacyFullContext" class="full-context text-xs">{{ store.selectedCharacterContext }}</pre>
          </div>

          <div class="rag-block">
            <p class="text-sm font-semibold text-gray-800">RAG 參數</p>
            <ul class="text-xs text-gray-700 space-y-1">
              <li>use_rag：{{ ragSettings.useRag ? 'true' : 'false' }}</li>
              <li>rag_top_k：{{ ragSettings.ragTopK }}</li>
              <li>project_id：{{ ragSettings.projectId || '—' }}</li>
              <li>novel_id：{{ ragSettings.novelId || '—' }}</li>
              <li>tab：{{ ragSettings.currentTab }}</li>
            </ul>
            <p class="hint text-[11px]">未來可在此展示 RAG 命中片段，目前僅顯示參數。</p>
          </div>

          <p v-if="!store.selectedCharacters.length && !legacyModeActive && !ragSettings.useRag" class="hint text-xs">
            目前沒有可顯示的上下文（尚未選擇角色或啟用 RAG）。
          </p>
        </div>
      </section>

      <section class="panel">
        <template v-if="currentTab !== 'Debug'">
          <h3>生成结果</h3>
          <div class="result">
            <pre>{{ mockResult }}</pre>
            <div class="meta-block">
              <p>模型：{{ metaForCurrentTab.model || metaForCurrentTab.llm_model_used || '未知' }}</p>
              <p>时间：{{ metaForCurrentTab.created_at || '未知' }}</p>
              <p class="llm-status">{{ llmStatusText(metaForCurrentTab) }}</p>
            </div>
          </div>
        </template>
        <template v-else>
          <div class="debug-tab">
            <div
              class="meta-block"
              v-if="(store.chapterResult as any)?.meta || (store.outlineResult as any)?.meta"
            >
              <h4>最近 StoryEngine 调用状态</h4>
              <p>
                {{
                  llmStatusText(
                    ((store.chapterResult as any)?.meta as StoryEngineMeta) ||
                      ((store.outlineResult as any)?.meta as StoryEngineMeta) ||
                      {}
                  )
                }}
              </p>
            </div>
            <div class="debug-subtabs">
              <button
                v-for="tab in debugTabs"
                :key="tab"
                class="subtab-btn"
                :class="{ active: currentDebugTab === tab }"
                @click="currentDebugTab = tab"
              >
                {{ tab }}
              </button>
            </div>

            <div v-if="currentDebugTab === 'Payload'" class="space-y-3">
              <section class="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3 shadow-sm space-y-2">
                <div class="flex items-center justify-between">
                  <div>
                    <p class="text-sm font-semibold text-gray-800">LLM Payload Debug</p>
                    <p class="text-xs text-gray-600">顯示最近一次 StoryEngine 請求的 prompts 與最終 payload</p>
                  </div>
                  <span class="text-xs text-gray-500">Tab：{{ currentTab }}</span>
                </div>
                <div v-if="payloadDebugData" class="space-y-2">
                  <details class="rounded-lg border border-slate-200 bg-white px-3 py-2">
                    <summary class="cursor-pointer text-sm font-semibold text-gray-800">System Prompt</summary>
                    <pre class="result mt-2 text-xs whitespace-pre-wrap">{{ payloadDebugData?.system_prompt || '—' }}</pre>
                  </details>
                  <details class="rounded-lg border border-slate-200 bg-white px-3 py-2">
                    <summary class="cursor-pointer text-sm font-semibold text-gray-800">Meta Prompt</summary>
                    <pre class="result mt-2 text-xs whitespace-pre-wrap">{{ payloadDebugData?.meta_prompt || '—' }}</pre>
                  </details>
                  <details class="rounded-lg border border-slate-200 bg-white px-3 py-2">
                    <summary class="cursor-pointer text-sm font-semibold text-gray-800">User Prompt</summary>
                    <pre class="result mt-2 text-xs whitespace-pre-wrap">{{ payloadDebugData?.user_prompt || '—' }}</pre>
                  </details>
                  <details class="rounded-lg border border-slate-200 bg-white px-3 py-2">
                    <summary class="cursor-pointer text-sm font-semibold text-gray-800">Model Config</summary>
                    <pre class="result mt-2 text-xs">{{ prettyJson(payloadDebugModelConfig) }}</pre>
                  </details>
                  <details class="rounded-lg border border-slate-200 bg-white px-3 py-2">
                    <summary class="cursor-pointer text-sm font-semibold text-gray-800">最終 LLM Payload</summary>
                    <pre class="result mt-2 text-xs">{{ prettyJson(payloadDebugPayload || payloadDebugData) }}</pre>
                  </details>
                  <details class="rounded-lg border border-slate-200 bg-white px-3 py-2">
                    <summary class="cursor-pointer text-sm font-semibold text-gray-800">RAG Snippets</summary>
                    <div class="space-y-2 mt-2" v-if="payloadDebugRagSnippets.length">
                      <pre
                        v-for="(snip, idx) in payloadDebugRagSnippets"
                        :key="idx"
                        class="result text-xs whitespace-pre-wrap"
                      >{{ prettyJson(snip) }}</pre>
                    </div>
                    <p v-else class="text-xs text-gray-500">無 RAG snippets</p>
                  </details>
                  <details class="rounded-lg border border-slate-200 bg-white px-3 py-2" v-if="payloadDebugMessages.length">
                    <summary class="cursor-pointer text-sm font-semibold text-gray-800">Prompts (messages)</summary>
                    <div class="space-y-2 mt-2">
                      <pre
                        v-for="(msg, idx) in payloadDebugMessages"
                        :key="idx"
                        class="result text-xs whitespace-pre-wrap"
                      >{{ prettyJson(msg) }}</pre>
                    </div>
                  </details>
                </div>
                <div v-else class="info info-loading">此請求未啟用 Payload Debug</div>
              </section>
              <div class="debug-actions">
                <button class="primary-btn" @click="onDebugClick">生成调试 Payload</button>
                <button class="secondary-btn" :disabled="ragPayloadLoading" @click="onFetchRagPayload">
                  {{ ragPayloadLoading ? '載入 RAG Snippets...' : '查看 RAG Snippets' }}
                </button>
              </div>
              <div v-if="debugLoading" class="info info-loading">正在生成调试 payload...</div>
              <div v-else-if="debugError" class="info info-error">{{ debugError }}</div>
              <div v-else-if="debugPayload">
                <section>
                  <h4>Payload JSON</h4>
                  <pre class="result">{{ prettyJson(debugPayload.payload) }}</pre>
                </section>
                <section>
                  <h4>TOON 片段</h4>
                  <div v-if="debugPayload.payload?.context">
                    <p><strong>World Entities TOON</strong></p>
                    <pre class="result">{{ debugPayload.payload.context.world_entities_toon }}</pre>
                    <p><strong>Characters TOON</strong></p>
                    <pre class="result">{{ debugPayload.payload.context.characters_toon }}</pre>
                  </div>
                  <div v-else>暂无 TOON 数据</div>
                </section>
                <section>
                  <h4>Vector RAG Snippets</h4>
                  <div v-if="vectorRagSnippets.length">
                    <div
                      v-for="(snip, idx) in vectorRagSnippets"
                      :key="snip.chunk_id || idx"
                      class="rag-snippet"
                    >
                      <div class="rag-meta">
                        <span>#{{ idx + 1 }}</span>
                        <span>score: {{ (snip.score ?? 0).toFixed(4) }}</span>
                        <span v-if="snip.document_id">doc: {{ snip.document_id }}</span>
                        <span v-if="snip.chunk_id">chunk: {{ snip.chunk_id }}</span>
                      </div>
                      <p class="rag-text">{{ snip.text || snip.content || '' }}</p>
                    </div>
                  </div>
                  <div v-else>暂无 vector_rag_snippets</div>
                </section>
              </div>
              <div v-else>暂无调试数据，请先点击上方按钮。</div>

              <section class="rag-payload" v-if="ragPayload">
                <h4>RAG Snippets (rag-payload)</h4>
                <div class="space-y-2">
                  <div v-for="(snip, idx) in ragPayload.rag_snippets" :key="snip.chunk_id || idx" class="rag-snippet">
                    <div class="rag-meta">
                      <span>#{{ idx + 1 }}</span>
                      <span>score: {{ (snip.score ?? 0).toFixed(4) }}</span>
                      <span v-if="snip.document_id">doc: {{ snip.document_id }}</span>
                      <span v-if="snip.chunk_id">chunk: {{ snip.chunk_id }}</span>
                    </div>
                    <p class="rag-text">{{ snip.text || '' }}</p>
                    <details class="text-xs text-gray-600">
                      <summary class="cursor-pointer">metadata</summary>
                      <pre class="result text-[11px]">{{ prettyJson(snip.metadata) }}</pre>
                    </details>
                  </div>
                </div>
                <details class="mt-2">
                  <summary class="cursor-pointer text-sm text-gray-700">base_payload</summary>
                  <pre class="result">{{ prettyJson(ragPayload.base_payload) }}</pre>
                </details>
              </section>
              <div v-else-if="ragPayloadError" class="info info-error">{{ ragPayloadError }}</div>

              <section class="rounded-lg border border-slate-200 bg-white px-4 py-3 shadow-sm">
                <div class="flex items-center justify-between">
                  <div>
                    <p class="text-sm font-semibold text-gray-800">Merged Context (payload_v2)</p>
                    <p class="text-xs text-gray-600">合併角色 / 世界書 / 故事 / RAG 的上下文，可展開分組</p>
                  </div>
                  <button class="secondary-btn" @click="showMergedContextPanel = !showMergedContextPanel">
                    {{ showMergedContextPanel ? '收起' : '展開' }}
                  </button>
                </div>
                <div v-if="mergedContextAvailable && showMergedContextPanel" class="space-y-3 mt-3">
                  <p v-if="mergedContextSnippet" class="text-xs text-gray-600">
                    Legacy text: {{ mergedContextSnippet }}
                  </p>
                  <div class="source-block">
                    <div class="flex items-center justify-between">
                      <p class="text-sm font-semibold text-gray-800">Characters ({{ characterContextBlocks.length }})</p>
                      <button class="secondary-btn text-xs" @click="mergedContextToggles.characters = !mergedContextToggles.characters">
                        {{ mergedContextToggles.characters ? '收起' : '展開' }}
                      </button>
                    </div>
                    <div v-if="mergedContextToggles.characters" class="space-y-1 mt-1">
                      <div v-for="char in characterContextBlocks" :key="char.id" class="text-xs text-gray-700">
                        <p>
                          <strong>{{ char.name }}</strong>
                          <span v-if="char.role" class="text-gray-500"> · {{ char.role }}</span>
                          <span v-if="char.tags?.length" class="text-gray-500"> · {{ char.tags.join('、') }}</span>
                          <span
                            v-if="char.importance !== undefined && char.importance !== null"
                            class="text-gray-500"
                          >
                            · importance: {{ char.importance }}
                          </span>
                        </p>
                        <p v-if="char.profile_summary" class="text-[11px] text-gray-600">
                          {{ char.profile_summary }}
                        </p>
                        <p v-if="char.citaf_signals" class="text-[11px] text-gray-500">
                          CITAF: {{ prettyJson(char.citaf_signals) }}
                        </p>
                      </div>
                      <p v-if="!characterContextBlocks.length" class="text-xs text-gray-500">無角色上下文</p>
                    </div>
                  </div>

                  <div class="source-block">
                    <div class="flex items-center justify-between">
                      <p class="text-sm font-semibold text-gray-800">
                        Worldbook ({{ worldbookContextBlocks.length }})
                      </p>
                      <button class="secondary-btn text-xs" @click="mergedContextToggles.worldbook = !mergedContextToggles.worldbook">
                        {{ mergedContextToggles.worldbook ? '收起' : '展開' }}
                      </button>
                    </div>
                    <div v-if="mergedContextToggles.worldbook" class="space-y-1 mt-1">
                      <div
                        v-for="(items, type) in worldbookGrouped"
                        :key="type"
                        class="rounded border border-slate-100 px-2 py-1"
                      >
                        <p class="text-xs font-semibold text-gray-700">{{ type }} · {{ items.length }}</p>
                        <ul class="list-disc list-inside text-[11px] text-gray-600">
                          <li v-for="item in items" :key="item.id">
                            <strong>{{ item.name }}</strong>
                            <span v-if="item.summary"> — {{ item.summary }}</span>
                            <span v-if="item.tags?.length" class="text-gray-500"> · {{ item.tags.join('、') }}</span>
                          </li>
                        </ul>
                      </div>
                      <p v-if="!worldbookContextBlocks.length" class="text-xs text-gray-500">無世界書上下文</p>
                    </div>
                  </div>

                  <div class="source-block">
                    <div class="flex items-center justify-between">
                      <p class="text-sm font-semibold text-gray-800">Story</p>
                      <button class="secondary-btn text-xs" @click="mergedContextToggles.story = !mergedContextToggles.story">
                        {{ mergedContextToggles.story ? '收起' : '展開' }}
                      </button>
                    </div>
                    <div v-if="mergedContextToggles.story" class="text-xs text-gray-700 mt-1 space-y-1">
                      <p v-if="storyContextBlock">
                        <span v-if="storyContextBlock.title"><strong>Title:</strong> {{ storyContextBlock.title }}</span>
                        <span v-if="storyContextBlock.chapter_id" class="ml-2"
                          >chapter_id: {{ storyContextBlock.chapter_id }}</span
                        >
                        <span v-if="storyContextBlock.outline_node_id" class="ml-2"
                          >outline_node_id: {{ storyContextBlock.outline_node_id }}</span
                        >
                      </p>
                      <p v-if="storyContextBlock?.summary">
                        <strong>Summary:</strong> {{ storyContextBlock.summary }}
                      </p>
                      <p v-if="storyContextBlock?.notes">
                        <strong>Notes:</strong> {{ storyContextBlock.notes }}
                      </p>
                      <p v-if="!storyContextBlock" class="text-xs text-gray-500">無故事上下文</p>
                    </div>
                  </div>

                  <div class="source-block">
                    <div class="flex items-center justify-between">
                      <p class="text-sm font-semibold text-gray-800">RAG ({{ ragContextBlocks.length }})</p>
                      <button class="secondary-btn text-xs" @click="mergedContextToggles.rag = !mergedContextToggles.rag">
                        {{ mergedContextToggles.rag ? '收起' : '展開' }}
                      </button>
                    </div>
                    <div v-if="mergedContextToggles.rag" class="space-y-1 mt-1">
                      <div v-for="snip in ragContextBlocks" :key="`${snip.doc_id}-${snip.chunk_id || '0'}`" class="text-xs text-gray-700">
                        <p>
                          <strong>{{ snip.doc_id }}</strong> / {{ snip.chunk_id || '—' }}
                          <span class="text-gray-500 ml-1">
                            hybrid: {{ (snip.hybrid_score ?? 0).toFixed(4) }},
                            vector: {{ (snip.vector_score ?? 0).toFixed(4) }},
                            keyword: {{ (snip.keyword_score ?? 0).toFixed(4) }}
                          </span>
                        </p>
                        <p class="text-[11px] text-gray-600">{{ truncateContent(snip.content, false, 160) }}</p>
                      </div>
                      <p v-if="!ragContextBlocks.length" class="text-xs text-gray-500">無 RAG 上下文</p>
                    </div>
                  </div>

                  <div class="source-block">
                    <div class="flex items-center justify-between">
                      <p class="text-sm font-semibold text-gray-800">Meta</p>
                      <button class="secondary-btn text-xs" @click="mergedContextToggles.meta = !mergedContextToggles.meta">
                        {{ mergedContextToggles.meta ? '收起' : '展開' }}
                      </button>
                    </div>
                    <div v-if="mergedContextToggles.meta" class="text-xs text-gray-700 mt-1">
                      <pre class="result text-[11px]">{{ prettyJson(mergedContextMeta) }}</pre>
                    </div>
                  </div>

                  <details class="rounded border border-slate-100 px-2 py-1">
                    <summary class="cursor-pointer text-xs text-gray-700">Raw merged_context</summary>
                    <pre class="result text-[11px] mt-2">{{ prettyJson(mergedContext) }}</pre>
                  </details>
                </div>
                <p v-else class="hint text-xs mt-2">尚無 merged_context，可先執行 Outline / Chapter 或生成 Debug Payload。</p>
              </section>
            </div>

            <div v-else class="space-y-3">
              <div class="meta-block" v-if="ragDebug">
                <h4>[RAG] 搜索參數</h4>
                <div class="rag-debug-grid">
                  <span>backend：{{ ragDebug.backend || '—' }}</span>
                  <span>query：{{ ragDebug.query || '—' }}</span>
                  <span>top_k：{{ ragDebug.top_k ?? '—' }}</span>
                  <span>alpha：{{ ragDebug.alpha ?? '—' }}</span>
                  <span>hit_count：{{ ragDebug.hit_count ?? ragHits.length }}</span>
                  <span>elapsed：{{ ragDebug.elapsed_ms ? `${ragDebug.elapsed_ms.toFixed(2)} ms` : '—' }}</span>
                </div>
              </div>
              <p v-if="ragEmptyMessage" class="hint text-sm">{{ ragEmptyMessage }}</p>
              <div v-else class="space-y-2">
                <div v-for="(hit, idx) in ragHits" :key="hitKey(hit, idx)" class="rag-hit-card">
                  <div class="rag-hit-header">
                    <div>
                      <p class="hit-title">[{{ hit.doc_id }} / {{ hit.chunk_id || '—' }}]</p>
                      <p class="hit-score">
                        hybrid: {{ formatScore(hit.hybrid_score) }}
                        <span class="text-gray-500 text-xs">
                          (vector: {{ formatScore(hit.vector_score) }} / keyword: {{ formatScore(hit.keyword_score) }})
                        </span>
                      </p>
                    </div>
                    <button class="secondary-btn" @click="toggleHitExpand(hitKey(hit, idx))">
                      {{ isHitExpanded(hitKey(hit, idx)) ? '收起全文' : '展開全文' }}
                    </button>
                  </div>
                  <p class="rag-text">
                    {{ truncateContent(hit.content || '', isHitExpanded(hitKey(hit, idx))) }}
                  </p>
                  <details class="text-xs text-gray-600">
                    <summary class="cursor-pointer">metadata</summary>
                    <pre class="result text-[11px]">{{ prettyJson(hit.metadata) }}</pre>
                  </details>
                </div>
              </div>
            </div>
          </div>
        </template>
      </section>

      <section v-if="currentTab !== 'Debug'" class="panel">
        <h3>上下文（世界书）</h3>
        <div v-if="contextLoading">正在载入世界书上下文…</div>
        <div v-else-if="contextError" class="info info-error">{{ contextError }}</div>
        <div v-else-if="worldbookContext">
          <div class="context-block">
            <h4>世界设定</h4>
            <ul>
              <li v-for="w in worldbookContext.world_entities" :key="w.id">
                {{ w.name }}（{{ w.type }}） - {{ w.summary }}
              </li>
            </ul>
          </div>
          <div class="context-block">
            <h4>角色</h4>
            <ul>
              <li v-for="c in worldbookContext.characters" :key="c.id">
                {{ c.name }} - {{ c.summary }}
                <span v-if="c.tags.length">[{{ c.tags.join('、') }}]</span>
              </li>
            </ul>
          </div>
          <div class="context-block">
            <h4>事件</h4>
            <ul>
              <li v-for="e in worldbookContext.events" :key="e.id">
                {{ e.name }} - {{ e.summary }}
              </li>
            </ul>
          </div>
          <div class="context-block" v-if="worldbookContext.novel_memory">
            <h4>当前记忆</h4>
            <p>未解决线索：{{ worldbookContext.novel_memory.open_loops.join('、') }}</p>
            <p v-if="worldbookContext.novel_memory.notes">备注：{{ worldbookContext.novel_memory.notes }}</p>
          </div>
        </div>
        <div v-else>暂无上下文数据</div>
      </section>
    </div>
    <div v-if="showCharacterPicker" class="modal-backdrop">
      <div class="modal">
        <div class="modal-header">
          <h4>選擇角色</h4>
          <button class="secondary-btn" @click="showCharacterPicker = false">關閉</button>
        </div>
        <div v-if="characterStore.loadingList" class="info info-loading">載入角色列表…</div>
        <div v-else-if="!characterStore.profiles.length" class="hint">尚無角色，請先在角色中心建立。</div>
        <ul v-else class="picker-list">
          <li
            v-for="profile in characterStore.profiles"
            :key="profile.id || profile.name"
            class="picker-item"
            @click="handleCharacterPick(profile)"
          >
            <div>
              <p class="picker-name">{{ profile.name || '未命名角色' }}</p>
              <p class="picker-meta">
                Project: {{ profile.project_id || '—' }} · Novel: {{ profile.novel_id || '—' }}
              </p>
            </div>
            <span v-if="profile.tags?.length" class="picker-tags">{{ profile.tags.slice(0, 3).join('、') }}</span>
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, reactive, watch } from 'vue'
import { storeToRefs } from 'pinia'
import axios from 'axios'
import { useStoryEngineStore, type StorySelectedCharacter, type GenerationPresetKey } from '@/stores/storyEngine'
import {
  postRagPayload,
  type RagPayloadResponse,
  type ChapterRequest,
  type StoryEngineResponseBase,
  type RagHit,
  type RagDebug,
  type StoryEnginePayload,
  type MergedContext,
  type CharacterContextBlock,
  type WorldbookContextBlock,
  type RagContextBlock,
  type StoryContextBlock,
} from '@/api/story'
import { useCharacterProfilesStore, type CharacterProfile } from '@/stores/characterProfiles'
import { useStoryEngineDebugStore } from '@/stores/storyEngineDebug'

type WorldbookEntityBrief = {
  id: string
  type: string
  name: string
  summary?: string | null
  tags: string[]
}

type NovelMemoryBrief = {
  character_states: Record<string, string>
  open_loops: string[]
  resolved_loops: string[]
  notes?: string | null
}

type WorldbookContextResponse = {
  world_entities: WorldbookEntityBrief[]
  characters: WorldbookEntityBrief[]
  items: WorldbookEntityBrief[]
  events: WorldbookEntityBrief[]
  novel_memory?: NovelMemoryBrief | null
}

const tabs = ['Outline', 'Chapter', 'Polish', 'Worldbuild', 'Brainstorm', 'Eval', 'Debug']
const currentTab = ref<string>('Outline')
const debugTabs = ['Payload', 'RAG'] as const
const currentDebugTab = ref<typeof debugTabs[number]>('Payload')

const store = useStoryEngineStore()
const characterStore = useCharacterProfilesStore()
const debugContextStore = useStoryEngineDebugStore()
const { generationSettings, activeGenerationPreset } = storeToRefs(store)
const isCurrentTabLoading = computed(
  () => store.isLoading && store.currentAction?.toLowerCase() === currentTab.value.toLowerCase()
)
const presetOptions = computed(() => store.generationPresets)
const modelOptions = [
  'gpt-4o-mini',
  'gpt-4o',
  'claude-3-5-sonnet',
  'qwen2-72b-instruct',
  'gpt-3.5-turbo',
  'llama3-70b-instruct',
]
const activePresetLabel = computed(() => {
  const matched = presetOptions.value.find(preset => preset.key === activeGenerationPreset.value)
  return matched?.name ?? 'Custom'
})

const form = ref({
  projectId: '',
  novelId: '',
  idea: '',
  chapterBrief: '',
  targetLang: 'zh-CN',
  tone: '',
  length: '',
  useRag: true,
  ragTopK: 5,
})

const worldbookContext = ref<WorldbookContextResponse | null>(null)
const contextLoading = ref(false)
const contextError = ref<string | null>(null)
const projectId = ref('demo-project') // TODO: 使用當前選中的專案 ID
const showCharacterPicker = ref(false)
const characterContextError = ref<string | null>(null)
const showFullCharacterContext = ref(false)
const hasCharacterContext = computed(
  () => store.selectedCharacters.length > 0 || !!store.selectedCharacterContext
)
const showDebugContext = ref(false)
const showDebugMergedContext = ref(false)
const showLegacyFullContext = ref(false)
const selectedCharacterLabel = computed(() => {
  if (store.selectedCharacters.length) return store.selectedCharacters[0].name || '未命名角色'
  return store.selectedCharacterName || '未選擇'
})
const mergedCharacterContext = computed(() => {
  if (store.selectedCharacters.length) {
    return store.selectedCharacters
      .map(char => {
        const title = char.name || char.id
        const body = char.context || '(無上下文)'
        return `[角色：${title}]\n${body}`
      })
      .join('\n\n')
  }
  return store.selectedCharacterContext || ''
})
const characterContextSnippet = computed(() => {
  const ctx = mergedCharacterContext.value
  if (!ctx) return ''
  return ctx.length > 200 ? `${ctx.slice(0, 200)}...` : ctx
})
const debugMergedContextSnippet = computed(() => {
  const text = mergedCharacterContext.value
  if (!text) return ''
  return text.length > 240 ? `${text.slice(0, 240)}...` : text
})
const legacyContextSnippet = computed(() => {
  const text = store.selectedCharacterContext
  if (!text) return ''
  return text.length > 200 ? `${text.slice(0, 200)}...` : text
})
const legacyModeActive = computed(
  () =>
    !store.selectedCharacters.length &&
    !!(store.selectedCharacterId || store.selectedCharacterName || store.selectedCharacterContext)
)
const ragSettings = computed(() => ({
  useRag: form.value.useRag,
  ragTopK: form.value.ragTopK,
  projectId: form.value.projectId,
  novelId: form.value.novelId,
  currentTab: currentTab.value,
}))
const onApplyPreset = (key: GenerationPresetKey) => store.setGenerationPreset(key)
const onModelInput = (value: string) => {
  const normalized = value.trim()
  store.updateGenerationSetting('model', normalized || null)
}
const onTemperatureChange = (value: number) => {
  const sanitized = Number.isFinite(value) ? Math.min(Math.max(value, 0), 1.2) : 0.7
  store.updateGenerationSetting('temperature', sanitized)
}
const onTopPChange = (value: number) => {
  const sanitized = Number.isFinite(value) ? Math.min(Math.max(value, 0), 1) : 0.9
  store.updateGenerationSetting('top_p', sanitized)
}
const onMaxTokensChange = (value: number) => {
  if (Number.isNaN(value)) {
    store.updateGenerationSetting('max_tokens', null)
    return
  }
  store.updateGenerationSetting('max_tokens', value > 0 ? Math.round(value) : null)
}

const toStoryResponse = (input: unknown): StoryEngineResponseBase | null => {
  if (input && typeof input === 'object') {
    return input as StoryEngineResponseBase
  }
  return null
}

const latestStoryResponse = computed<StoryEngineResponseBase | null>(() => {
  const chapter = toStoryResponse(store.chapterResult)
  const outline = toStoryResponse(store.outlineResult)
  if (currentTab.value === 'Chapter' && chapter) return chapter
  if (currentTab.value === 'Outline' && outline) return outline
  return chapter || outline
})

const ragHits = computed<RagHit[]>(() => latestStoryResponse.value?.rag_hits ?? [])
const ragDebug = computed<RagDebug | null>(() => latestStoryResponse.value?.rag_debug ?? null)
const payloadDebugData = computed<PayloadDebug | null>(() => {
  const debugVal = latestStoryResponse.value?.payload_debug
  if (debugVal && typeof debugVal === 'object') {
    return debugVal as PayloadDebug
  }
  return null
})
const payloadDebugModelConfig = computed<Record<string, unknown> | null>(() => {
  const config = payloadDebugData.value?.model_config
  return config && typeof config === 'object' ? config : null
})
const payloadDebugPayload = computed<Record<string, unknown> | null>(() => {
  const data = payloadDebugData.value
  if (!data) return null
  const payload =
    (data.llm_payload as Record<string, unknown> | undefined) ||
    (data.payload_builder_output as Record<string, unknown> | undefined)
  return payload && typeof payload === 'object' ? payload : null
})
const payloadDebugRagSnippets = computed<unknown[]>(() => {
  const snippets = payloadDebugData.value?.rag_snippets
  if (Array.isArray(snippets)) return snippets
  return []
})
const payloadDebugMessages = computed<Array<Record<string, unknown>>>(() => {
  const messages = payloadDebugData.value?.messages
  if (!Array.isArray(messages)) return []
  return messages.filter((msg): msg is Record<string, unknown> => Boolean(msg) && typeof msg === 'object')
})

const fetchWorldbookContext = async () => {
  contextLoading.value = true
  contextError.value = null
  try {
    const res = await axios.get('/api/worldbook/context', { params: { project_id: projectId.value } })
    worldbookContext.value = res.data
  } catch (e: any) {
    console.error(e)
    contextError.value = '加载世界书上下文失败'
  } finally {
    contextLoading.value = false
  }
}

onMounted(() => {
  fetchWorldbookContext()
  if (!characterStore.profiles.length) {
    characterStore.fetchProfiles()
  }
})

const mockResult = computed(() => {
  switch (currentTab.value) {
    case 'Outline':
      return store.outlineResult || '（占位）大纲结果'
    case 'Chapter':
      return store.chapterResult || '（占位）章节结果'
    case 'Polish':
      return store.polishResult || '（占位）润色结果'
    case 'Worldbuild':
      return store.worldbuildResult || '（占位）世界构建结果'
    case 'Brainstorm':
      return store.brainstormResult || '（占位）脑洞列表'
    case 'Eval':
      return store.evalResult || '（占位）评估结果'
    default:
      return ''
  }
})

type StoryEngineMeta = {
  llm_fallback?: boolean
  llm_error?: string | null
  model?: string
  llm_model_used?: string
  temperature?: number
  created_at?: string
  [key: string]: any
}

type PayloadDebug = {
  system_prompt?: string | null
  meta_prompt?: string | null
  user_prompt?: string | null
  model_config?: Record<string, unknown> | null
  rag_snippets?: unknown
  payload_builder_output?: Record<string, unknown> | null
  llm_payload?: Record<string, unknown> | null
  messages?: Array<Record<string, unknown>> | null
}

const outlineMeta = computed<StoryEngineMeta>(() => {
  const res = store.outlineResult as any
  return res?.meta ?? {}
})

const chapterMeta = computed<StoryEngineMeta>(() => {
  const res = store.chapterResult as any
  return res?.meta ?? {}
})

const metaForCurrentTab = computed<StoryEngineMeta>(() => {
  if (currentTab.value === 'Outline') return outlineMeta.value
  if (currentTab.value === 'Chapter') return chapterMeta.value
  const res = mockResult.value as any
  return res?.meta ?? {}
})

const llmStatusText = (meta: StoryEngineMeta) => {
  if (meta?.llm_fallback) {
    return `⚠️ 本次为 fallback，原因：${meta.llm_error || '未知'}`
  }
  return `✅ LLM 生成，模型：${meta?.model || meta?.llm_model_used || '未知'}，温度：${meta?.temperature ?? '未知'}`
}

type StoryDebugPayloadContext = {
  vector_rag_snippets?: any[]
  world_entities_toon?: unknown
  characters_toon?: unknown
  [key: string]: unknown
}
type StoryDebugPayload = {
  payload: {
    context?: StoryDebugPayloadContext
    [key: string]: unknown
  }
}
type ChapterPayload = ChapterRequest & {
  meta?: {
    character_context?: string | null
    character_id?: string | null
    character_name?: string | null
  }
}
type OutlinePayload = {
  project_id: string
  novel_id?: string | null
  idea: string
  target_lang: string
  style_prefs?: Record<string, unknown> | null
  use_rag?: boolean
  rag_top_k?: number
  meta?: {
    character_context?: string | null
    character_id?: string | null
    character_name?: string | null
  }
}

const debugPayload = ref<StoryDebugPayload | null>(null)
const debugLoading = ref(false)
const debugError = ref<string | null>(null)
const ragPayload = ref<RagPayloadResponse | null>(null)
const ragPayloadLoading = ref(false)
const ragPayloadError = ref<string | null>(null)
const vectorRagSnippets = computed(() => {
  if (debugPayload.value?.payload?.context?.vector_rag_snippets) {
    return debugPayload.value.payload.context.vector_rag_snippets as any[]
  }
  const chapterMeta = (store.chapterResult as any)?.meta
  const outlineMeta = (store.outlineResult as any)?.meta
  const meta = chapterMeta || outlineMeta || {}
  return (
    meta?.vector_rag_snippets ||
    meta?.llm_payload_preview?.context?.vector_rag_snippets ||
    []
  )
})
watch(
  () => latestStoryResponse.value,
  response => {
    debugContextStore.setFromResponse(response)
  },
  { deep: true, immediate: true }
)
watch(
  () => debugPayload.value,
  payload => {
    debugContextStore.setFromDebugPayload(payload)
  },
  { deep: true }
)
const {
  mergedContext,
  mergedContextText,
  mergedContextMeta,
  characterContextBlocks,
  worldbookContextBlocks,
  ragContextBlocks,
  storyContextBlock,
} = storeToRefs(debugContextStore)
const worldbookGrouped = computed<Record<string, WorldbookContextBlock[]>>(() => {
  const groups: Record<string, WorldbookContextBlock[]> = {}
  worldbookContextBlocks.value.forEach(block => {
    if (!groups[block.entity_type]) {
      groups[block.entity_type] = []
    }
    groups[block.entity_type].push(block)
  })
  return groups
})
const mergedContextAvailable = computed(
  () => Boolean(mergedContext.value) || Boolean(mergedContextText.value)
)
const mergedContextSnippet = computed(() => {
  const text = mergedContextText.value
  if (!text) return ''
  return text.length > 200 ? `${text.slice(0, 200)}...` : text
})
const showMergedContextPanel = ref(false)
const mergedContextToggles = reactive({
  characters: true,
  worldbook: true,
  story: true,
  rag: true,
  meta: false,
})

const expandedHitIds = ref<Record<string, boolean>>({})
const hitKey = (hit: RagHit, idx: number) => `${hit.doc_id}-${hit.chunk_id ?? idx}`
const isHitExpanded = (key: string) => Boolean(expandedHitIds.value[key])
const toggleHitExpand = (key: string) => {
  expandedHitIds.value[key] = !expandedHitIds.value[key]
}
const truncateContent = (content: string, expanded: boolean, limit = 200) => {
  if (expanded) return content
  return content.length > limit ? `${content.slice(0, limit)}...` : content
}
const formatScore = (value?: number | null) => (value ?? 0).toFixed(4)
const ragEmptyMessage = computed(() => {
  if (!form.value.useRag) return '本次 StoryEngine 請求未使用 RAG'
  if (!ragHits.value.length) return '尚無 RAG 搜尋結果'
  return ''
})

const prettyJson = (obj: unknown) => {
  try {
    return JSON.stringify(obj, null, 2)
  } catch {
    return String(obj)
  }
}

const fetchDebugPayload = async (payload: Record<string, any>) => {
  debugLoading.value = true
  debugError.value = null
  try {
    const res = await axios.post('/api/story/debug/payload', payload)
    debugPayload.value = res.data
  } catch (e: any) {
    console.error(e)
    debugError.value = '加载 Debug Payload 失败'
  } finally {
    debugLoading.value = false
  }
}

const buildMetaWithCharacter = () =>
  store.selectedCharacters.length
    ? {
        character_context: store.selectedCharacters[0].context,
        character_id: store.selectedCharacters[0].id,
        character_name: store.selectedCharacters[0].name,
        characters: store.selectedCharacters.map(c => ({
          id: c.id,
          name: c.name,
          context: c.context,
        })),
        characters_merged_context: mergedCharacterContext.value,
      }
    : store.selectedCharacterContext
      ? {
          character_context: store.selectedCharacterContext,
          character_id: store.selectedCharacterId,
          character_name: store.selectedCharacterName,
          characters: [],
          characters_merged_context: store.selectedCharacterContext,
        }
      : undefined

const buildChapterRequest = (): ChapterPayload => {
  const base: ChapterPayload = {
    project_id: form.value.projectId || 'demo-project',
    novel_id: form.value.novelId || 'demo-novel',
    chapter_id: null,
    outline_node_id: null,
    chapter_brief: form.value.chapterBrief || '测试章节简介',
    target_lang: form.value.targetLang,
    style_prefs: form.value.tone || form.value.length ? { tone: form.value.tone, length: form.value.length } : null,
    use_rag: form.value.useRag,
    rag_top_k: form.value.ragTopK,
  }
  const meta = buildMetaWithCharacter()
  return meta ? { ...base, meta } : base
}

const onDebugClick = () => {
  fetchDebugPayload(buildChapterRequest())
}

const onFetchRagPayload = async () => {
  ragPayloadLoading.value = true
  ragPayloadError.value = null
  try {
    ragPayload.value = await postRagPayload(buildChapterRequest())
  } catch (err: any) {
    ragPayloadError.value = err?.response?.data?.detail || err?.message || '拉取 RAG payload 失敗'
    ragPayload.value = null
  } finally {
    ragPayloadLoading.value = false
  }
}

const handleGenerate = async () => {
  try {
    if (currentTab.value === 'Outline') {
      const payload: OutlinePayload = {
        project_id: form.value.projectId,
        novel_id: form.value.novelId,
        idea: form.value.idea,
        target_lang: form.value.targetLang,
        style_prefs: { tone: form.value.tone, length: form.value.length },
        use_rag: form.value.useRag,
        rag_top_k: form.value.ragTopK,
      }
      const meta = buildMetaWithCharacter()
      await store.generateOutline(meta ? { ...payload, meta } : payload)
    } else if (currentTab.value === 'Chapter') {
      const payload = {
        project_id: form.value.projectId,
        novel_id: form.value.novelId,
        chapter_brief: form.value.chapterBrief,
        target_lang: form.value.targetLang,
        style_prefs: { tone: form.value.tone, length: form.value.length },
        use_rag: form.value.useRag,
        rag_top_k: form.value.ragTopK,
      }
      const meta = buildMetaWithCharacter()
      await store.generateChapter(meta ? { ...payload, meta } : payload)
    } else if (currentTab.value === 'Polish') {
      await store.polishText({
        project_id: form.value.projectId,
        novel_id: form.value.novelId,
        chapter_brief: form.value.chapterBrief,
        target_lang: form.value.targetLang,
        style_prefs: { tone: form.value.tone, length: form.value.length },
        text: form.value.chapterBrief || '示例文本',
      })
    } else if (currentTab.value === 'Worldbuild') {
      await store.worldbuild({
        project_id: form.value.projectId,
        seed: form.value.idea || '世界观种子',
        target_lang: form.value.targetLang,
      })
    } else if (currentTab.value === 'Brainstorm') {
      await store.brainstorm({
        project_id: form.value.projectId,
        brief: form.value.idea || '脑洞需求',
        count: 3,
        target_lang: form.value.targetLang,
      })
    } else if (currentTab.value === 'Eval') {
      await store.evalText({
        project_id: form.value.projectId,
        novel_id: form.value.novelId,
        text: form.value.chapterBrief || '要评估的文本',
        metrics: ['pacing', 'conflict'],
        target_lang: form.value.targetLang,
      })
    }
  } catch (err) {
    console.error('StoryEngine 调用失败', err)
  }
}

const handleVoiceClick = () => {
  console.log('voice clicked')
}

const openCharacterPicker = async () => {
  characterContextError.value = null
  showCharacterPicker.value = true
  if (!characterStore.profiles.length && !characterStore.loadingList) {
    await characterStore.fetchProfiles()
  }
}

const handleCharacterPick = async (profile: CharacterProfile) => {
  if (!profile.id) return
  characterContextError.value = null
  showCharacterPicker.value = false
  const ctx = await characterStore.fetchCharacterContext(profile.id)
  if (ctx?.context_text) {
    store.addSelectedCharacter({ id: profile.id, name: profile.name ?? null, context: ctx.context_text })
    store.setCharacterContext(profile.id, ctx.context_text)
  } else {
    store.setCharacterContext(profile.id, null)
    characterContextError.value = characterStore.contextError || '載入角色上下文失敗'
  }
  showFullCharacterContext.value = false
}

const clearCharacterContext = () => {
  store.clearSelectedCharacters()
  characterContextError.value = null
  showFullCharacterContext.value = false
}
</script>

<style scoped>
.page {
  display: flex;
  flex-direction: column;
  gap: 12px;
  padding: 16px;
}
.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.title {
  font-size: 24px;
  font-weight: 700;
  margin: 0;
}
.subtitle {
  color: #6b7280;
  margin: 4px 0 0;
}
.mic-btn {
  border: 1px solid #e5e7eb;
  background: #fff;
  padding: 8px 12px;
  border-radius: 8px;
  cursor: pointer;
}
.tabs {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}
.tab-btn {
  padding: 8px 12px;
  border-radius: 8px;
  border: 1px solid #e5e7eb;
  background: #fff;
  cursor: pointer;
}
.tab-btn.active {
  background: #4f46e5;
  color: #fff;
  border-color: #4f46e5;
}
.grid {
  display: grid;
  grid-template-columns: 1fr 1fr 0.8fr;
  gap: 12px;
  align-items: start;
}
.panel {
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.form {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.generation-panel {
  border: 1px dashed #e5e7eb;
  border-radius: 10px;
  padding: 10px;
  background: #f8fafc;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.generation-panel__header {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}
.generation-panel__title {
  margin: 0;
  font-weight: 700;
}
.generation-panel__subtitle {
  margin: 2px 0 0;
  color: #6b7280;
  font-size: 12px;
}
.preset-chips {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  align-items: center;
}
.chip-btn {
  border: 1px solid #e5e7eb;
  background: #fff;
  border-radius: 10px;
  padding: 8px 10px;
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 120px;
}
.chip-btn.active {
  border-color: #2563eb;
  background: #eff6ff;
}
.chip-title {
  font-weight: 600;
}
.chip-desc {
  font-size: 12px;
  color: #6b7280;
}
.generation-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 10px;
}
.slider-field {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 8px;
  background: #fff;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.slider-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  font-size: 13px;
}
.slider-control {
  display: grid;
  grid-template-columns: 1fr 90px;
  gap: 6px;
  align-items: center;
}
.slider-value {
  font-weight: 600;
  color: #111827;
}
.field {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 14px;
}
.field-row {
  display: flex;
  gap: 8px;
}
.flex-1 {
  flex: 1;
}
input,
textarea,
select {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 8px;
  font-size: 14px;
}
.primary-btn {
  background: #2563eb;
  color: #fff;
  border: none;
  padding: 10px 14px;
  border-radius: 10px;
  cursor: pointer;
}
.secondary-btn {
  background: #f3f4f6;
  color: #111827;
  border: 1px solid #e5e7eb;
  padding: 10px 14px;
  border-radius: 10px;
  cursor: pointer;
}
.hint {
  font-size: 12px;
  color: #6b7280;
}
.context-card {
  border: 1px dashed #e5e7eb;
  border-radius: 10px;
  padding: 8px;
  background: #f8fafc;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.context-card__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.context-card__title {
  margin: 0;
  font-weight: 600;
}
.context-card__subtitle {
  margin: 2px 0 0;
  font-size: 12px;
  color: #6b7280;
}
.context-card__actions {
  display: flex;
  gap: 6px;
}
.context-snippet {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.snippet-text {
  font-size: 13px;
  color: #111827;
  line-height: 1.4;
}
.full-context {
  max-height: 200px;
  background: #fff;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 8px;
  overflow: auto;
  font-size: 12px;
}
.result {
  min-height: 200px;
  background: #f8fafc;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 10px;
  overflow: auto;
}
.context-block {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 8px;
  background: #f9fafb;
  margin-bottom: 8px;
}
.context-block h4 {
  margin: 0 0 4px;
}
.context-block ul {
  margin: 0;
  padding-left: 16px;
}
.debug-toggle {
  margin-top: 4px;
}
.debug-panel {
  border: 1px dashed #e5e7eb;
  border-radius: 10px;
  padding: 10px;
  background: #f8fafc;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.debug-table {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  overflow: hidden;
}
.debug-table__row {
  display: grid;
  grid-template-columns: 1.2fr 1fr 0.6fr;
  gap: 4px;
  padding: 6px 8px;
  font-size: 12px;
}
.debug-table__head {
  background: #eef2ff;
  font-weight: 600;
}
.legacy-block {
  border-top: 1px dashed #e5e7eb;
  padding-top: 6px;
}
.rag-block {
  border-top: 1px dashed #e5e7eb;
  padding-top: 6px;
}
.info {
  padding: 8px;
  border-radius: 8px;
}
.info-loading {
  background: #eef2ff;
  color: #312e81;
}
.info-error {
  background: #fef2f2;
  color: #991b1b;
}
.meta-block {
  margin-top: 8px;
  font-size: 12px;
  color: #6b7280;
}
.llm-status {
  margin-top: 4px;
  color: #111827;
  font-weight: 600;
}
.rag-snippet {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 8px;
  margin-bottom: 6px;
  background: #f8fafc;
}
.rag-meta {
  display: flex;
  gap: 8px;
  font-size: 12px;
  color: #6b7280;
}
.rag-text {
  font-size: 13px;
  color: #111827;
  margin: 4px 0 0;
}
.debug-subtabs {
  display: flex;
  gap: 6px;
  margin: 6px 0;
}
.subtab-btn {
  padding: 6px 10px;
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  background: #fff;
  cursor: pointer;
  font-size: 13px;
}
.subtab-btn.active {
  background: #eef2ff;
  border-color: #c7d2fe;
  color: #3730a3;
}
.rag-debug-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 6px;
  font-size: 12px;
  color: #374151;
}
.rag-hit-card {
  border: 1px solid #e5e7eb;
  border-radius: 10px;
  padding: 8px;
  background: #f9fafb;
}
.rag-hit-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.hit-title {
  margin: 0;
  font-size: 14px;
  font-weight: 600;
}
.hit-score {
  margin: 2px 0 0;
  font-size: 12px;
  color: #374151;
}
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.4);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 40;
}
.modal {
  background: #fff;
  border-radius: 12px;
  padding: 12px;
  width: 420px;
  max-height: 70vh;
  overflow: auto;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
}
.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}
.picker-list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.picker-item {
  border: 1px solid #e5e7eb;
  border-radius: 8px;
  padding: 8px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  cursor: pointer;
  background: #f8fafc;
}
.picker-item:hover {
  border-color: #6366f1;
}
.picker-name {
  margin: 0;
  font-weight: 600;
}
.picker-meta {
  margin: 2px 0 0;
  font-size: 12px;
  color: #6b7280;
}
.picker-tags {
  font-size: 12px;
  color: #4f46e5;
}
</style>
