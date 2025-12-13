<template>
  <n-card :bordered="false" class="admin-card">
    <template #header>
      <div class="card-header">
        <span class="card-title">提示词管理</span>
        <n-space :size="12">
          <n-button quaternary size="small" @click="fetchPrompts" :loading="loading">
            刷新
          </n-button>
          <n-button type="primary" size="small" @click="openCreateModal">
            新建 Prompt
          </n-button>
        </n-space>
      </div>
    </template>

    <n-space vertical size="large">
      <n-alert v-if="error" type="error" closable @close="error = null">
        {{ error }}
      </n-alert>

      <n-spin :show="loading">
        <n-alert type="info" class="mb-3" :bordered="false">
          <div class="text-sm space-y-1 text-slate-700">
            <p>請確認各流程提示詞：導入拆解（含技能階級樹/鉤子/金句）、資源綁定、章節寫作、評估、委員會、靈感、聊天助手。</p>
            <p>章節/角色相關模板已支援 MBTI / 人格標籤與角色庫引用的佔位符，調整後記得保存並可比較預設差異。</p>
          </div>
        </n-alert>
        <div :class="['prompt-layout', { mobile: isMobile }]">
          <div class="prompt-sidebar">
            <div class="sidebar-filter">
              <n-select
                v-model:value="stageFilter"
                size="small"
                :options="stageOptions"
                placeholder="全部阶段"
                clearable
              />
            </div>
            <n-scrollbar class="prompt-scroll">
              <n-empty v-if="!filteredPrompts.length && !loading" description="暂无提示词" />
              <n-space v-else vertical size="small">
                <n-button
                  v-for="prompt in filteredPrompts"
                  :key="prompt.id"
                  type="primary"
                  :ghost="selectedPrompt?.id !== prompt.id"
                  quaternary
                  block
                  @click="selectPrompt(prompt)"
                >
                  <div class="prompt-item">
                    <div class="prompt-name">
                      <span class="prompt-title">{{ prompt.title || prompt.name }}</span>
                      <span class="prompt-name__meta">
                        <span v-if="prompt.stage" class="stage-pill">{{ formatStage(prompt.stage) }}</span>
                        <span
                          v-if="prompt.default_status?.has_default"
                          :class="['default-pill', prompt.default_status?.in_sync ? 'synced' : 'diff']"
                        >
                          {{ prompt.default_status?.in_sync ? '預設同步' : defaultBadgeLabel(prompt.default_status) }}
                        </span>
                        <span
                          v-if="auditMissing.has(prompt.name)"
                          class="audit-pill missing"
                          title="缺少預設，請套用"
                        >缺預設</span>
                        <span
                          v-if="auditOutOfSync.has(prompt.id)"
                          class="audit-pill diff"
                          title="與預設不同步，建議檢查"
                        >待同步</span>
                      </span>
                    </div>
                    <n-tag v-if="prompt.tags?.length" size="tiny" type="info">
                      {{ prompt.tags.length }}
                    </n-tag>
                  </div>
                </n-button>
              </n-space>
            </n-scrollbar>
          </div>

          <div class="prompt-editor">
            <div v-if="!selectedPrompt" class="empty-editor">
              <n-empty description="请选择一个提示词以编辑" />
            </div>
            <div v-else class="editor-content">
              <n-form label-placement="top" :model="editForm">
                <div v-if="selectedPrompt?.stage || selectedPrompt?.description || selectedPrompt?.source_path" class="prompt-meta">
                  <div class="meta-row">
                    <span class="meta-label">流程階段</span>
                    <span class="meta-value">
                      {{ formatStage(selectedPrompt?.stage) || '未指定' }}
                    </span>
                  </div>
                  <div v-if="selectedPrompt?.description" class="meta-row">
                    <span class="meta-label">說明</span>
                    <span class="meta-value">{{ selectedPrompt?.description }}</span>
                  </div>
                  <div v-if="selectedPrompt?.source_path" class="meta-row">
                    <span class="meta-label">預設檔案</span>
                    <span class="meta-value code">{{ selectedPrompt?.source_path }}</span>
                  </div>
                </div>
                <div v-if="shouldShowDefaultBox" class="default-section">
                  <n-alert :type="defaultAlertType" :bordered="false" class="default-alert">
                    <n-spin :show="defaultInfoLoading" size="small">
                      <div v-if="defaultInfo" class="default-alert__content">
                        <div class="default-alert__text">
                          <p class="default-alert__label">內建預設</p>
                          <p class="default-alert__path">{{ defaultInfo.source_path || 'prompts/ 內建檔案' }}</p>
                          <p v-if="defaultDiffSummary?.hasDiff" class="default-alert__status">
                            已偏離預設：行差 {{ defaultDiffSummary.lineDelta }} · 字差 {{ defaultDiffSummary.charDelta }}
                          </p>
                          <p v-else class="default-alert__status">
                            當前內容與預設一致，可直接同步。
                          </p>
                        </div>
                        <n-space size="small" align="center">
                          <n-button size="small" tertiary @click="openDefaultModal">
                            查看/比較
                          </n-button>
                          <n-popconfirm
                            positive-text="套用"
                            negative-text="取消"
                            @positive-click="applyDefaultContent"
                          >
                            <template #trigger>
                              <n-button
                                size="small"
                                type="primary"
                                secondary
                                :loading="applyingDefault"
                                :disabled="applyingDefault"
                              >
                                套用預設
                              </n-button>
                            </template>
                            確認將內容覆蓋為預設版本？
                          </n-popconfirm>
                        </n-space>
                      </div>
                      <div v-else class="default-alert__content">
                        <p class="default-alert__status">
                          {{ defaultInfoError || DEFAULT_NO_BLUEPRINT_MESSAGE }}
                        </p>
                      </div>
                    </n-spin>
                  </n-alert>
                </div>
                <n-form-item label="唯一标识">
                  <n-input v-model:value="editForm.name" disabled />
                </n-form-item>
                <n-form-item label="标题">
                  <n-input
                    v-model:value="editForm.title"
                    placeholder="用于后台识别的标题，可为空"
                  />
                </n-form-item>
                <n-form-item label="标签">
                  <n-dynamic-tags
                    v-model:value="editForm.tags"
                    size="small"
                    placeholder="输入标签后回车"
                  />
                </n-form-item>
              <n-form-item label="提示词内容">
                <n-input
                  v-model:value="editForm.content"
                  type="textarea"
                  :autosize="{ minRows: isMobile ? 8 : 16, maxRows: 40 }"
                  placeholder="请输入完整的提示词内容..."
                  class="prompt-textarea"
                />
              </n-form-item>
            </n-form>
            <n-divider dashed>JSON → TOON 预览</n-divider>
            <div class="toon-preview-panel">
              <template v-if="toonPreview.state === 'ready'">
                <div class="token-stats">
                  <div class="token-stat">
                    <p>JSON 估算 Token</p>
                    <strong>{{ toonPreview.jsonTokens }}</strong>
                  </div>
                  <div class="token-stat">
                    <p>TOON 估算 Token</p>
                    <strong>{{ toonPreview.toonTokens }}</strong>
                  </div>
                  <div class="token-stat">
                    <p>差异</p>
                    <strong :class="toonPreview.savedTokens >= 0 ? 'positive' : 'negative'">
                      {{ toonPreview.savedTokens >= 0 ? '−' : '+' }}{{ Math.abs(toonPreview.savedTokens) }}
                    </strong>
                    <span class="token-percent">
                      {{ toonPreview.savedTokens >= 0 ? '节省' : '增加' }}
                      {{ Math.abs(toonPreview.savedPercent) }}%
                    </span>
                  </div>
                </div>
                <div class="toon-preview-columns">
                  <div class="toon-preview-column">
                    <div class="preview-heading">JSON（格式化）</div>
                    <pre class="toon-preview-code">{{ toonPreview.prettyJson }}</pre>
                  </div>
                  <div class="toon-preview-column">
                    <div class="preview-heading">TOON</div>
                    <pre class="toon-preview-code">{{ toonPreview.toonOutput }}</pre>
                  </div>
                </div>
              </template>
              <n-alert
                v-else-if="toonPreview.state === 'error'"
                type="warning"
                class="toon-preview-alert"
                :bordered="false"
              >
                当前提示词不是合法 JSON，无法转换：{{ toonPreview.message }}
              </n-alert>
              <p v-else class="toon-preview-hint">
                在提示词内容中贴入合法 JSON，即可自动生成 TOON 版本并比较 Token 用量。
              </p>
            </div>
            <n-divider dashed>历史版本</n-divider>
              <n-spin :show="versionsLoading">
                <n-empty v-if="!versions.length" description="暂无历史版本" />
                <n-list v-else class="version-list">
                  <n-list-item v-for="version in versions" :key="version.version">
                    <div class="version-item">
                      <div class="version-meta">
                        <span class="version-title">版本 #{{ version.version }}</span>
                        <span class="version-info">
                          <n-time :time="new Date(version.created_at)" format="yyyy-MM-dd HH:mm" />
                          <span v-if="version.created_by" class="version-author"> · {{ version.created_by }}</span>
                        </span>
                      </div>
                      <div class="version-actions">
                        <n-tooltip trigger="hover" placement="top">
                          <template #trigger>
                            <n-button quaternary size="small" @click="previewVersion(version)">
                              查看
                            </n-button>
                          </template>
                          查看该版本内容
                        </n-tooltip>
                        <n-popconfirm
                          positive-text="恢复"
                          negative-text="取消"
                          @positive-click="restoreVersion(version)"
                        >
                          <template #trigger>
                            <n-button type="primary" secondary size="small">
                              恢复
                            </n-button>
                          </template>
                          确认将提示词恢复到版本 #{{ version.version }}？
                        </n-popconfirm>
                      </div>
                    </div>
                  </n-list-item>
                </n-list>
              </n-spin>
              <n-space justify="end">
                <n-popconfirm
                  v-if="selectedPrompt"
                  placement="bottom"
                  positive-text="删除"
                  negative-text="取消"
                  type="error"
                  @positive-click="deletePrompt"
                >
                  <template #trigger>
                    <n-button type="error" quaternary :loading="deleting">
                      删除
                    </n-button>
                  </template>
                  确认删除该 Prompt？
                </n-popconfirm>
                <n-button type="primary" :loading="saving" @click="savePrompt">
                  保存修改
                </n-button>
              </n-space>
            </div>
          </div>
        </div>
      </n-spin>
    </n-space>
  </n-card>

  <n-modal v-model:show="createModalVisible" preset="card" title="新建 Prompt" class="prompt-modal">
    <n-form label-placement="top" :model="createForm">
      <n-form-item label="唯一标识（必填）">
        <n-input v-model:value="createForm.name" placeholder="例如 concept / outline" />
      </n-form-item>
      <n-form-item label="标题">
        <n-input v-model:value="createForm.title" placeholder="可选，用于后台展示" />
      </n-form-item>
      <n-form-item label="标签">
        <n-dynamic-tags
          v-model:value="createForm.tags"
          size="small"
          placeholder="输入标签后回车"
        />
      </n-form-item>
      <n-form-item label="内容">
        <n-input
          v-model:value="createForm.content"
          type="textarea"
          :autosize="{ minRows: 10, maxRows: 30 }"
          placeholder="输入提示词内容..."
        />
      </n-form-item>
    </n-form>
    <template #footer>
      <n-space justify="end">
        <n-button quaternary @click="closeCreateModal">取消</n-button>
        <n-button type="primary" :loading="creating" @click="createPrompt">创建</n-button>
      </n-space>
    </template>
  </n-modal>

  <n-modal
    v-model:show="defaultModalVisible"
    preset="card"
    title="預設內容對比"
    class="default-modal"
    :style="{ width: isMobile ? '92vw' : '860px' }"
  >
    <n-spin :show="defaultInfoLoading">
      <template v-if="defaultInfo">
        <div class="diff-summary">
          <div>
            <p class="diff-summary__label">來源</p>
            <p class="diff-summary__value">{{ defaultInfo.source_path || 'prompts/ 內建檔案' }}</p>
          </div>
          <div class="diff-summary__stats">
            <div>
              <span>行差</span>
              <strong>{{ defaultDiffSummary?.lineDelta ?? 0 }}</strong>
            </div>
            <div>
              <span>字差</span>
              <strong>{{ defaultDiffSummary?.charDelta ?? 0 }}</strong>
            </div>
          </div>
        </div>
        <div v-if="diffRows.length" class="diff-viewer">
          <div
            v-for="(row, index) in diffRows"
            :key="index"
            :class="['diff-row', row.type]"
          >
            <span class="diff-sign">
              {{ row.type === 'add' ? '+' : row.type === 'remove' ? '-' : ' ' }}
            </span>
            <pre class="diff-text">{{ row.value || ' ' }}</pre>
          </div>
        </div>
        <n-alert
          v-else
          type="success"
          :bordered="false"
          class="diff-equal"
        >
          當前內容與預設一致。
        </n-alert>
        <n-alert
          v-if="diffRowsTruncated"
          type="warning"
          :bordered="false"
          class="diff-warning"
        >
          差異較長，僅顯示前 {{ DIFF_MAX_ROWS }} 行。
        </n-alert>
        <n-divider dashed />
        <div class="default-columns">
          <div>
            <p class="default-columns__title">當前內容</p>
            <pre class="default-columns__code">{{ editForm.content }}</pre>
          </div>
          <div>
            <p class="default-columns__title">預設內容</p>
            <pre class="default-columns__code">{{ defaultInfo.content }}</pre>
          </div>
        </div>
      </template>
      <n-empty v-else description="此提示詞沒有預設內容" />
    </n-spin>
    <template #footer>
      <n-space justify="end">
        <n-button quaternary @click="defaultModalVisible = false">关闭</n-button>
        <n-button
          v-if="defaultInfo"
          type="primary"
          :loading="applyingDefault"
          @click="applyDefaultContent"
        >
          套用預設
        </n-button>
      </n-space>
    </template>
  </n-modal>

  <n-modal
    v-model:show="versionPreviewVisible"
    preset="card"
    :title="versionPreview ? `版本 #${versionPreview.version} 内容预览` : ''"
    class="version-preview-modal"
    :style="{ width: isMobile ? '90vw' : '640px' }"
    @after-leave="versionPreview = null"
  >
    <div v-if="versionPreview">
      <p class="preview-meta">
        <n-time :time="new Date(versionPreview.created_at)" format="yyyy-MM-dd HH:mm:ss" />
        <span v-if="versionPreview.created_by"> · {{ versionPreview.created_by }}</span>
      </p>
      <p v-if="versionPreview.title" class="preview-title">{{ versionPreview.title }}</p>
      <pre class="preview-content">{{ versionPreview.content }}</pre>
      <div v-if="versionPreview.tags?.length" class="preview-tags">
        <n-tag v-for="tag in versionPreview.tags" :key="tag" size="small" type="info" class="preview-tag">
          {{ tag }}
        </n-tag>
      </div>
    </div>
    <template #footer>
      <n-space justify="end">
        <n-button quaternary @click="closeVersionPreview">关闭</n-button>
        <n-button type="primary" @click="versionPreview && restoreVersion(versionPreview)">
          恢复此版本
        </n-button>
      </n-space>
    </template>
  </n-modal>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import {
  NAlert,
  NButton,
  NCard,
  NDynamicTags,
  NEmpty,
  NForm,
  NFormItem,
  NInput,
  NList,
  NListItem,
  NModal,
  NPopconfirm,
  NSelect,
  NScrollbar,
  NSpace,
  NSpin,
  NTag,
  NTime,
  NDivider,
  NTooltip
} from 'naive-ui'

import {
  AdminAPI,
  type PromptCreatePayload,
  type PromptDefaultPayload,
  type PromptItem,
  type PromptVersionItem,
  type PromptDefaultStatus
} from '@/api/admin'
import { useAlert } from '@/composables/useAlert'
import { encode } from '@toon-format/toon'
import { estimateTokenCount } from 'tokenx'

const { showAlert } = useAlert()

const prompts = ref<PromptItem[]>([])
const selectedPrompt = ref<PromptItem | null>(null)
const loading = ref(false)
const saving = ref(false)
const deleting = ref(false)
const creating = ref(false)
const error = ref<string | null>(null)
const auditMissing = ref(new Set<string>())
const auditOutOfSync = ref(new Set<number>())
const editForm = reactive({
  name: '',
  title: '',
  content: '',
  tags: [] as string[]
})

type ToonPreviewState =
  | { state: 'empty' }
  | { state: 'error'; message: string }
  | {
    state: 'ready'
    prettyJson: string
    toonOutput: string
    jsonTokens: number
    toonTokens: number
    savedTokens: number
    savedPercent: number
  }

type DiffRow = { type: 'same' | 'add' | 'remove'; value: string }
type DiffComputation = { rows: DiffRow[]; truncated: boolean }
const DIFF_MAX_ROWS = 600

const toonPreview = computed<ToonPreviewState>(() => {
  const raw = editForm.content?.trim()
  if (!raw) return { state: 'empty' }
  try {
    const parsed = JSON.parse(raw)
    const prettyJson = JSON.stringify(parsed, null, 2)
    const toonOutput = encode(parsed, { indent: 2, keyFolding: 'safe' })
    const jsonTokens = estimateTokenCount(prettyJson)
    const toonTokens = estimateTokenCount(toonOutput)
    const savedTokens = jsonTokens - toonTokens
    const savedPercent = jsonTokens > 0 ? Number(((savedTokens / jsonTokens) * 100).toFixed(1)) : 0
    return {
      state: 'ready',
      prettyJson,
      toonOutput,
      jsonTokens,
      toonTokens,
      savedTokens,
      savedPercent
    }
  } catch (error) {
    return {
      state: 'error',
      message: error instanceof Error ? error.message : 'JSON 解析失败'
    }
  }
})

const createModalVisible = ref(false)
const createForm = reactive<PromptCreatePayload>({
  name: '',
  title: '',
  content: '',
  tags: []
})

const formatStage = (stage?: string | null) => {
  if (!stage) return ''
  const mapping: Record<string, string> = {
    concept: '概念',
    blueprint: '蓝图',
    outline: '大纲',
    writing: '写作',
    evaluation: '评审',
    extraction: '摘要',
    resource: '资源',
    inspiration: '灵感',
    council: '委员会',
    assistant: '助手',
  }
  return mapping[stage] || stage
}

const stageFilter = ref<string | null>('all')
const filteredPrompts = computed(() =>
  stageFilter.value && stageFilter.value !== 'all'
    ? prompts.value.filter((item) => item.stage === stageFilter.value)
    : prompts.value,
)
const availableStages = computed(() => {
  const set = new Set<string>()
  prompts.value.forEach((item) => {
    if (item.stage) {
      set.add(item.stage)
    }
  })
  return Array.from(set)
})

const stageOptions = computed(() => {
  const options = [{ label: '全部阶段', value: 'all' }]
  availableStages.value.forEach((stage) => {
    options.push({ label: formatStage(stage), value: stage })
  })
  return options
})

const formatDelta = (value: number) => (value > 0 ? `+${value}` : `${value}`)

const defaultBadgeLabel = (status?: PromptDefaultStatus | null) => {
  if (!status) return ''
  if (status.in_sync) return '預設同步'
  return `Δ ${formatDelta(status.char_delta)}`
}

const fetchAudit = async () => {
  try {
    const result = await AdminAPI.auditPrompts()
    auditMissing.value = new Set(result.missing || [])
    const outIds = new Set<number>()
    ;(result.out_of_sync || []).forEach((item: any) => {
      if (item.id) outIds.add(item.id)
    })
    auditOutOfSync.value = outIds
  } catch (err) {
    console.warn('Audit prompts failed', err)
  }
}

const computeLineDiff = (current: string, baseline: string): DiffComputation => {
  const currentLines = current.split('\n')
  const baselineLines = baseline.split('\n')
  const m = currentLines.length
  const n = baselineLines.length
  const dp: number[][] = Array.from({ length: m + 1 }, () => new Array(n + 1).fill(0))
  for (let i = m - 1; i >= 0; i -= 1) {
    for (let j = n - 1; j >= 0; j -= 1) {
      if (currentLines[i] === baselineLines[j]) {
        dp[i][j] = dp[i + 1][j + 1] + 1
      } else {
        dp[i][j] = Math.max(dp[i + 1][j], dp[i][j + 1])
      }
    }
  }
  const rows: DiffRow[] = []
  const append = (row: DiffRow) => {
    if (rows.length >= DIFF_MAX_ROWS) {
      return false
    }
    rows.push(row)
    return true
  }
  let i = 0
  let j = 0
  while (i < m && j < n) {
    if (currentLines[i] === baselineLines[j]) {
      if (!append({ type: 'same', value: currentLines[i] })) {
        return { rows, truncated: true }
      }
      i += 1
      j += 1
    } else if (dp[i + 1][j] >= dp[i][j + 1]) {
      if (!append({ type: 'add', value: currentLines[i] })) {
        return { rows, truncated: true }
      }
      i += 1
    } else {
      if (!append({ type: 'remove', value: baselineLines[j] })) {
        return { rows, truncated: true }
      }
      j += 1
    }
  }
  for (; i < m; i += 1) {
    if (!append({ type: 'add', value: currentLines[i] })) {
      return { rows, truncated: true }
    }
  }
  for (; j < n; j += 1) {
    if (!append({ type: 'remove', value: baselineLines[j] })) {
      return { rows, truncated: true }
    }
  }
  return { rows, truncated: false }
}

const diffComputation = computed<DiffComputation>(() => {
  if (!defaultModalVisible.value || !defaultInfo.value) {
    return { rows: [], truncated: false }
  }
  return computeLineDiff(editForm.content || '', defaultInfo.value.content || '')
})

const diffRows = computed(() => diffComputation.value.rows)
const diffRowsTruncated = computed(() => diffComputation.value.truncated)

const versions = ref<PromptVersionItem[]>([])
const versionsLoading = ref(false)
const versionPreview = ref<PromptVersionItem | null>(null)
const versionPreviewVisible = ref(false)
const defaultInfo = ref<PromptDefaultPayload | null>(null)
const defaultInfoLoading = ref(false)
const defaultInfoError = ref<string | null>(null)
const defaultModalVisible = ref(false)
const applyingDefault = ref(false)
let defaultFetchToken = 0
const DEFAULT_NO_BLUEPRINT_MESSAGE = '此提示詞沒有綁定預設檔案'

const shouldShowDefaultBox = computed(() => {
  if (!selectedPrompt.value) return false
  return (
    Boolean(selectedPrompt.value.default_status?.has_default) ||
    defaultInfoLoading.value ||
    defaultInfo.value !== null ||
    Boolean(defaultInfoError.value)
  )
})

const defaultDiffSummary = computed(() => {
  if (defaultInfo.value) {
    const current = editForm.content || ''
    const baseline = defaultInfo.value.content || ''
    const hasDiff = current !== baseline
    const lineDelta = Math.abs(current.split('\n').length - baseline.split('\n').length)
    const charDelta = Math.abs(current.length - baseline.length)
    return {
      hasDiff,
      lineDelta,
      charDelta,
    }
  }
  const status = selectedPrompt.value?.default_status
  if (status?.has_default) {
    return {
      hasDiff: !status.in_sync,
      lineDelta: Math.abs(status.line_delta),
      charDelta: Math.abs(status.char_delta),
    }
  }
  return null
})

const defaultAlertType = computed<'success' | 'warning'>(() => {
  const summary = defaultDiffSummary.value
  if (!summary) return 'warning'
  return summary.hasDiff ? 'warning' : 'success'
})

const isMobile = ref(false)

const updateLayout = () => {
  isMobile.value = window.innerWidth < 920
}

const loadDefaultContent = async (promptId: number) => {
  const requestId = ++defaultFetchToken
  defaultInfoLoading.value = true
  defaultInfo.value = null
  defaultInfoError.value = null
  try {
    const payload = await AdminAPI.getPromptDefault(promptId)
    if (requestId !== defaultFetchToken) return
    defaultInfo.value = payload
  } catch (err) {
    if (requestId !== defaultFetchToken) return
    const message = err instanceof Error ? err.message : '獲取預設內容失敗'
    if (message.includes('沒有預設')) {
      defaultInfoError.value = DEFAULT_NO_BLUEPRINT_MESSAGE
    } else {
      defaultInfoError.value = message
    }
  } finally {
    if (requestId === defaultFetchToken) {
      defaultInfoLoading.value = false
    }
  }
}

const openDefaultModal = () => {
  if (!defaultInfo.value && !defaultInfoLoading.value) {
    showAlert(defaultInfoError.value || DEFAULT_NO_BLUEPRINT_MESSAGE, 'info')
    return
  }
  defaultModalVisible.value = true
}

const fetchPrompts = async () => {
  loading.value = true
  error.value = null
  try {
    prompts.value = await AdminAPI.listPrompts()
    await fetchAudit()
    if (selectedPrompt.value) {
      const refreshed = prompts.value.find((item) => item.id === selectedPrompt.value?.id)
      if (refreshed) {
        selectPrompt(refreshed)
      } else {
        resetSelection()
      }
    } else if (prompts.value.length) {
      selectPrompt(prompts.value[0])
    }
  } catch (err) {
    error.value = err instanceof Error ? err.message : '获取提示词列表失败'
  } finally {
    loading.value = false
  }
}

const resetSelection = () => {
  selectedPrompt.value = null
  editForm.name = ''
  editForm.title = ''
  editForm.content = ''
  editForm.tags = []
  versions.value = []
  versionPreview.value = null
  defaultInfo.value = null
  defaultInfoError.value = null
  defaultModalVisible.value = false
  defaultInfoLoading.value = false
  defaultFetchToken += 1
}

const selectPrompt = (prompt: PromptItem) => {
  selectedPrompt.value = prompt
  editForm.name = prompt.name
  editForm.title = prompt.title || ''
  editForm.content = prompt.content
  editForm.tags = prompt.tags ? [...prompt.tags] : []
  loadVersions(prompt.id)
  loadDefaultContent(prompt.id)
}

const savePrompt = async () => {
  if (!selectedPrompt.value) return
  if (!editForm.content.trim()) {
    showAlert('提示词内容不能为空', 'error')
    return
  }
  saving.value = true
  try {
    const updated = await AdminAPI.updatePrompt(selectedPrompt.value.id, {
      title: editForm.title || undefined,
      content: editForm.content,
      tags: editForm.tags
    })
    selectPrompt(updated)
    const index = prompts.value.findIndex((item) => item.id === updated.id)
    if (index !== -1) {
      prompts.value.splice(index, 1, updated)
    }
    showAlert('保存成功', 'success')
  } catch (err) {
    showAlert(err instanceof Error ? err.message : '保存失败', 'error')
  } finally {
    saving.value = false
  }
}

const deletePrompt = async () => {
  if (!selectedPrompt.value) return
  deleting.value = true
  try {
    await AdminAPI.deletePrompt(selectedPrompt.value.id)
    showAlert('删除成功', 'success')
    prompts.value = prompts.value.filter((item) => item.id !== selectedPrompt.value?.id)
    resetSelection()
  } catch (err) {
    showAlert(err instanceof Error ? err.message : '删除失败', 'error')
  } finally {
    deleting.value = false
  }
}

const loadVersions = async (promptId: number) => {
  versionsLoading.value = true
  try {
    versions.value = await AdminAPI.listPromptVersions(promptId)
  } catch (err) {
    versions.value = []
    showAlert(err instanceof Error ? err.message : '获取历史版本失败', 'error')
  } finally {
    versionsLoading.value = false
  }
}

const applyDefaultContent = async () => {
  if (!selectedPrompt.value) return false
  applyingDefault.value = true
  try {
    const updated = await AdminAPI.resetPromptToDefault(selectedPrompt.value.id)
    const index = prompts.value.findIndex((item) => item.id === updated.id)
    if (index !== -1) {
      prompts.value.splice(index, 1, updated)
    }
    selectPrompt(updated)
    defaultModalVisible.value = false
    showAlert('已套用預設內容', 'success')
    return true
  } catch (err) {
    showAlert(err instanceof Error ? err.message : '套用預設失敗', 'error')
    return false
  } finally {
    applyingDefault.value = false
  }
}

const previewVersion = (version: PromptVersionItem) => {
  versionPreview.value = version
  versionPreviewVisible.value = true
}

const closeVersionPreview = () => {
  versionPreviewVisible.value = false
  versionPreview.value = null
}

const restoreVersion = async (version: PromptVersionItem) => {
  saving.value = true
  try {
    const restored = await AdminAPI.restorePromptVersion(version.prompt_id, version.version)
    const index = prompts.value.findIndex((item) => item.id === restored.id)
    if (index !== -1) {
      prompts.value.splice(index, 1, restored)
    }
    selectPrompt(restored)
    showAlert(`已恢复到版本 #${version.version}`, 'success')
    if (versionPreview.value?.version === version.version) {
      versionPreviewVisible.value = false
      versionPreview.value = null
    }
  } catch (err) {
    showAlert(err instanceof Error ? err.message : '恢复版本失败', 'error')
  } finally {
    saving.value = false
  }
}

const openCreateModal = () => {
  createModalVisible.value = true
}

const closeCreateModal = () => {
  createModalVisible.value = false
  createForm.name = ''
  createForm.title = ''
  createForm.content = ''
  createForm.tags = []
}

const createPrompt = async () => {
  if (!createForm.name.trim() || !createForm.content.trim()) {
    showAlert('名称与内容均为必填项', 'error')
    return
  }
  creating.value = true
  try {
    const created = await AdminAPI.createPrompt({
      name: createForm.name.trim(),
      title: createForm.title?.trim() || undefined,
      content: createForm.content,
      tags: createForm.tags?.length ? [...createForm.tags] : undefined
    })
    prompts.value.unshift(created)
    selectPrompt(created)
    showAlert('创建成功', 'success')
    closeCreateModal()
  } catch (err) {
    showAlert(err instanceof Error ? err.message : '创建失败', 'error')
  } finally {
    creating.value = false
  }
}

watch(
  () => selectedPrompt.value?.id,
  () => {
    defaultModalVisible.value = false
  },
)

onMounted(() => {
  updateLayout()
  window.addEventListener('resize', updateLayout)
  fetchPrompts()
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', updateLayout)
})
</script>

<style scoped>
.admin-card {
  width: 100%;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 16px;
}

.card-title {
  font-size: 1.25rem;
  font-weight: 600;
  color: #1f2937;
}

.prompt-layout {
  display: flex;
  align-items: stretch;
  gap: 20px;
  min-height: 420px;
}

.prompt-layout.mobile {
  flex-direction: column;
}

.prompt-sidebar {
  width: 260px;
  flex-shrink: 0;
}

.sidebar-filter {
  margin-bottom: 12px;
}

.prompt-layout.mobile .prompt-sidebar {
  width: 100%;
  max-height: 220px;
}

.prompt-scroll {
  max-height: 520px;
}

.prompt-layout.mobile .prompt-scroll {
  max-height: 200px;
}

.prompt-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  font-weight: 500;
}

.prompt-name {
  display: flex;
  align-items: center;
  gap: 6px;
  overflow: hidden;
}

.prompt-title {
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  margin-right: 4px;
}

.stage-pill {
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.02em;
  padding: 2px 6px;
  border-radius: 9999px;
  background: #eef2ff;
  color: #4338ca;
}

.default-pill {
  font-size: 10px;
  font-weight: 600;
  padding: 2px 6px;
  border-radius: 9999px;
  text-transform: none;
}

.default-pill.synced {
  background: #d1fae5;
  color: #065f46;
}

.default-pill.diff {
  background: #fef3c7;
  color: #92400e;
}

.prompt-editor {
  flex: 1;
  min-width: 0;
}

.empty-editor {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px 0;
}

.editor-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.version-list {
  max-height: 280px;
  overflow-y: auto;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 4px 0;
}

.version-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.version-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.version-title {
  font-weight: 600;
  color: #1f2937;
}

.version-info {
  font-size: 12px;
  color: #6b7280;
}

.version-author {
  color: #4b5563;
}

.version-actions {
  display: flex;
  gap: 8px;
}

.version-preview-modal .preview-meta {
  font-size: 13px;
  color: #6b7280;
  margin-bottom: 8px;
}

.version-preview-modal .preview-title {
  font-weight: 600;
  margin-bottom: 8px;
}

.version-preview-modal .preview-content {
  white-space: pre-wrap;
  font-family: 'JetBrains Mono', Consolas, 'Courier New', monospace;
  background-color: #f8fafc;
  padding: 12px;
  border-radius: 8px;
  max-height: 320px;
  overflow: auto;
}

.preview-tags {
  margin-top: 12px;
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.prompt-textarea :deep(textarea) {
  font-family: 'Fira Code', 'JetBrains Mono', 'SFMono-Regular', Menlo, Monaco, Consolas, monospace;
  font-size: 14px;
  line-height: 1.5;
}

.prompt-modal {
  max-width: min(720px, 90vw);
}

.prompt-meta {
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 12px 16px;
  margin-bottom: 12px;
  background: #f8fafc;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.prompt-meta .meta-row {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.prompt-meta .meta-label {
  font-size: 11px;
  text-transform: uppercase;
  color: #94a3b8;
  letter-spacing: 0.08em;
}

.prompt-meta .meta-value {
  font-size: 13px;
  color: #1f2937;
}

.prompt-meta .meta-value.code {
  font-family: 'Fira Code', 'JetBrains Mono', monospace;
  font-size: 12px;
  color: #334155;
  word-break: break-all;
}

.toon-preview-panel {
  border: 1px solid #e2e8f0;
  border-radius: 16px;
  padding: 16px;
  background-color: #f8fafc;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.token-stats {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.token-stat {
  flex: 1;
  min-width: 140px;
  background-color: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 12px;
}

.token-stat p {
  margin: 0;
  font-size: 12px;
  color: #6b7280;
}

.token-stat strong {
  display: block;
  font-size: 20px;
  margin-top: 6px;
  color: #111827;
}

.token-stat strong.positive {
  color: #15803d;
}

.token-stat strong.negative {
  color: #b91c1c;
}

.token-percent {
  display: block;
  font-size: 12px;
  margin-top: 4px;
  color: #475569;
}

.toon-preview-columns {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 12px;
}

.toon-preview-column {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.preview-heading {
  font-size: 13px;
  font-weight: 600;
  color: #1f2937;
}

.toon-preview-code {
  background-color: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 12px;
  max-height: 300px;
  overflow: auto;
  white-space: pre-wrap;
  font-family: 'Fira Code', 'JetBrains Mono', 'SFMono-Regular', Menlo, Monaco, Consolas, monospace;
  font-size: 12px;
  line-height: 1.5;
}

.toon-preview-hint {
  margin: 0;
  font-size: 13px;
  color: #475569;
}

.toon-preview-alert {
  margin: 0;
}

.default-section {
  margin-bottom: 12px;
}

.default-alert {
  border-radius: 12px;
  padding: 0;
}

.default-alert__content {
  display: flex;
  justify-content: space-between;
  gap: 12px;
  padding: 8px 0;
  align-items: flex-start;
}

.default-alert__text {
  flex: 1;
  min-width: 0;
}

.default-alert__label {
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #94a3b8;
  margin-bottom: 4px;
}

.default-alert__path {
  font-family: 'Fira Code', 'JetBrains Mono', monospace;
  font-size: 12px;
  color: #1f2937;
  word-break: break-all;
  margin-bottom: 4px;
}

.default-alert__status {
  font-size: 13px;
  color: #1f2937;
  margin: 0;
}

.diff-summary {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: center;
  margin-bottom: 16px;
}

.diff-summary__label {
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: #94a3b8;
  margin-bottom: 4px;
}

.diff-summary__value {
  font-family: 'Fira Code', 'JetBrains Mono', monospace;
  font-size: 12px;
  color: #1e293b;
  word-break: break-all;
}

.diff-summary__stats {
  display: flex;
  gap: 16px;
}

.diff-summary__stats span {
  font-size: 12px;
  color: #475569;
  display: block;
}

.diff-summary__stats strong {
  font-size: 20px;
  color: #111827;
}

.diff-viewer {
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  background-color: #f8fafc;
  max-height: 280px;
  overflow: auto;
}

.diff-row {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 6px 12px;
  font-family: 'Fira Code', 'JetBrains Mono', monospace;
  font-size: 12px;
}

.diff-row:nth-child(odd) {
  background-color: #fff;
}

.diff-row.add {
  background-color: #ecfdf5;
}

.diff-row.remove {
  background-color: #fef2f2;
}

.diff-sign {
  width: 16px;
  font-weight: 600;
  color: #64748b;
}

.diff-text {
  white-space: pre-wrap;
  margin: 0;
  flex: 1;
}

.diff-warning,
.diff-equal {
  margin-top: 12px;
}

.default-columns {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
}

.default-columns__title {
  font-size: 13px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 6px;
}

.default-columns__code {
  white-space: pre-wrap;
  border: 1px solid #e2e8f0;
  border-radius: 12px;
  padding: 12px;
  background-color: #f8fafc;
  font-family: 'Fira Code', 'JetBrains Mono', monospace;
  font-size: 12px;
  max-height: 260px;
  overflow: auto;
}

.default-modal :deep(.n-modal__content) {
  max-height: 80vh;
  overflow: auto;
}

@media (max-width: 1023px) {
  .prompt-sidebar {
    width: 220px;
  }
}

@media (max-width: 767px) {
  .card-title {
    font-size: 1.125rem;
  }
}
</style>
