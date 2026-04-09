<template>
  <section class="snapshot-viewer">
    <header class="snapshot-header">
      <div>
        <h3>Snapshot Viewer</h3>
        <p class="subtitle">Read-only view of the prompt snapshot.</p>
      </div>
    </header>

    <div v-if="!result.ok" class="snapshot-error">
      Error: {{ result.error }}
    </div>

    <div v-else class="snapshot-body">
      <div class="panel">
        <h4>Snapshot History</h4>
        <p class="placeholder" data-testid="index-refreshed-at">
          Index refreshed at: {{ indexRefreshedAt || "N/A" }}
        </p>
        <p v-if="isLatestSelected" class="placeholder" data-testid="latest-badge">Latest</p>
        <div v-if="showReadLatestWarning" class="snapshot-error" data-testid="read-latest-warning">
          ⚠️ 你目前查看的是舊版本（非 Latest）
          <button class="refresh-button" type="button" data-testid="jump-to-latest" @click="jumpToLatest">
            回到 Latest
          </button>
        </div>
        <div v-if="shouldSuggestFallback" class="snapshot-error" data-testid="auto-fallback-hint">
          <p>当前内容不是最新版本，且检测到更新。</p>
          <button
            class="refresh-button"
            type="button"
            data-testid="auto-fallback-to-latest"
            @click="jumpToLatest"
          >
            回到 Latest
          </button>
        </div>
        <div v-if="shouldSuggestAutoMode" class="snapshot-error" data-testid="auto-mode-hint">
          <p>🔔 系统侦测到较新的版本</p>
          <button class="refresh-button" type="button" data-testid="auto-mode-return-latest" @click="jumpToLatest">
            回到 Latest
          </button>
          <button class="refresh-button" type="button" data-testid="auto-mode-ignore" @click="ignoreAutoMode">
            忽略本次
          </button>
        </div>
        <p v-if="listLoading" class="placeholder">Loading...</p>
        <p v-else-if="listError || snapshots.length === 0" class="placeholder">N/A</p>
        <div v-else class="history-row">
          <label class="history-label" for="snapshot-history-select">Select snapshot</label>
          <input
            id="snapshot-history-search"
            class="history-search"
            data-testid="snapshot-history-search"
            type="text"
            v-model="searchQuery"
            placeholder="Search snapshots"
          />
          <p v-if="filteredSnapshots.length === 0" class="placeholder">No matches</p>
          <select id="snapshot-history-select" v-model="selectedId" data-testid="snapshot-history-select">
            <option v-for="item in filteredSnapshots" :key="item.snapshot_id" :value="item.snapshot_id">
              {{ formatHistoryLabel(item) }}
            </option>
          </select>
          <button class="refresh-button" type="button" @click="refreshHistory">Refresh history</button>
          <button v-if="autoMode === 'off'" class="refresh-button" type="button" data-testid="auto-mode-enable" @click="enableAutoMode">
            开启自动建议
          </button>
        </div>
        <div
          v-if="!listLoading && !listError && snapshots.length > 0"
          class="history-selected"
          data-testid="snapshot-history-selected-detail"
        >
          <p class="history-line">{{ selectedHistoryLine1 }}</p>
          <p class="history-line">{{ selectedHistoryLine2 }}</p>
        </div>
        <div class="history-selected" data-testid="read-latest-debug-panel">
          <p class="history-line">selected_snapshot_id={{ selectedId || "N/A" }}</p>
          <p class="history-line">latest_snapshot_id={{ latestSnapshotId || "N/A" }}</p>
          <p class="history-line">is_latest={{ isLatestSelected ? "true" : "false" }}</p>
          <p class="history-line">index_refreshed_at={{ indexRefreshedAt || "N/A" }}</p>
          <p class="history-line">index_cache_state={{ indexCacheState }}</p>
          <p class="history-line">snapshot_cache_state={{ snapshotCacheState }}</p>
          <p class="history-line">
            auto_fallback_suggested={{ shouldSuggestFallback ? "true" : "false" }}
          </p>
          <p class="history-line" data-testid="read-latest-decision-trace">
            decision_trace: mode={{ autoMode }}; selected_snapshot_id={{ selectedId || "N/A" }};
            latest_snapshot_id={{ latestSnapshotId || "N/A" }}; is_latest={{ isLatestSelected ? "true" : "false" }};
            selected_missing={{ selectedIs404 ? "true" : "false" }}; index_drift={{ indexDrift ? "true" : "false" }};
            pinned_suppressed={{ isSelectedPinned ? "true" : "false" }};
            suggested={{ shouldSuggestAutoMode ? "true" : "false" }}; reason={{ decisionReason }}
          </p>
        </div>
      </div>

      <div v-if="viewError" class="snapshot-error">
        Error: {{ viewError }}
      </div>

      <div class="panel">
        <h4>Snapshot Path</h4>
        <p v-if="!selectedRelativePath" class="placeholder">N/A</p>
        <div v-else class="path-row">
          <span class="path-text">{{ selectedRelativePath }}</span>
          <button class="copy-button" type="button" @click="copyPath">Copy</button>
        </div>
        <p v-if="copyError" class="snapshot-error">Error: {{ copyError }}</p>
        <div v-if="isMacOS">
          <p v-if="!selectedRelativePath" class="placeholder">N/A</p>
          <div v-else class="path-row" data-testid="open-hint-row">
            <span class="path-text">{{ openInFinderHint }}</span>
            <button class="copy-button" type="button" @click="copyOpenHint">Copy command</button>
          </div>
        </div>
      </div>

      <div class="panel">
        <h4>Snapshot Diff</h4>
        <p v-if="diffUnavailable" class="placeholder">N/A</p>
        <p v-if="diffUnavailable" class="diff-summary" data-testid="diff-summary">N/A</p>
        <div v-else class="diff-row">
          <div class="diff-selectors">
            <div>
              <label class="history-label" for="snapshot-diff-a">Snapshot A</label>
              <select id="snapshot-diff-a" v-model="diffAId">
                <option v-for="item in snapshots" :key="item.snapshot_id" :value="item.snapshot_id">
                  {{ item.snapshot_id }}
                </option>
              </select>
            </div>
            <div>
              <label class="history-label" for="snapshot-diff-b">Snapshot B</label>
              <select id="snapshot-diff-b" v-model="diffBId">
                <option v-for="item in snapshots" :key="item.snapshot_id" :value="item.snapshot_id">
                  {{ item.snapshot_id }}
                </option>
              </select>
            </div>
            <button
              class="compare-button"
              type="button"
              data-testid="diff-swap-ab"
              :disabled="diffSwapDisabled"
              @click="swapDiffAB"
            >
              Swap A/B
            </button>
            <button
              class="compare-button"
              type="button"
              data-testid="diff-vs-latest"
              :disabled="diffLatestDisabled"
              @click="compareWithLatest"
            >
              Diff vs latest
            </button>
            <button
              class="compare-button"
              type="button"
              data-testid="compare-with-pinned"
              :disabled="comparePinnedDisabled"
              @click="compareWithPinned"
            >
              Compare with pinned
            </button>
          </div>
          <div class="diff-block">
            <p class="diff-label">Generation Result</p>
            <p class="diff-summary" data-testid="diff-summary">
              {{ diffSummaryText }}
            </p>
            <p v-if="generationDiffLines.length === 0" class="placeholder">N/A</p>
            <pre v-else>{{ generationDiffLines.join('\n') }}</pre>
          </div>
          <div class="diff-block">
            <p class="diff-label">Evaluation Preview</p>
            <p v-if="evaluationDiffLines.length === 0" class="placeholder">N/A</p>
            <pre v-else>{{ evaluationDiffLines.join('\n') }}</pre>
          </div>
        </div>
      </div>

      <div class="panel">
        <h4>Pinned Snapshot</h4>
        <p v-if="!pinnedSnapshot" class="placeholder">N/A</p>
        <div v-else class="pin-panel">
          <div class="pin-row">
            <span>snapshot_id: {{ pinnedSnapshot.snapshot_id ?? 'N/A' }}</span>
            <span>snapshot_sha256: {{ pinnedSnapshot.snapshot_sha256 ?? 'N/A' }}</span>
          </div>
          <div class="pin-content">
            <p class="pin-label">generation_result</p>
            <pre>{{ pinGenerationResult }}</pre>
          </div>
          <button class="pin-button" type="button" data-testid="unpin-button" @click="unpinSnapshot">
            Unpin
          </button>
        </div>
        <button
          v-if="result.ok"
          class="pin-button"
          type="button"
          data-testid="pin-button"
          @click="pinSnapshot"
        >
          Pin current
        </button>
      </div>

      <div class="panel">
        <h4>Export</h4>
        <p v-if="!result.snapshot?.sha256" class="placeholder">N/A</p>
        <button v-else class="export-button" type="button" @click="exportSnapshot">
          Export snapshot
        </button>
      </div>

      <div class="panel">
        <h4>Publish Draft</h4>
        <p v-if="!result.snapshot?.sha256" class="placeholder">N/A</p>
        <div v-else class="publish-row">
          <label class="history-label" for="publish-draft-preset">Preset</label>
          <select id="publish-draft-preset" v-model="publishPreset" data-testid="publish-draft-preset">
            <option value="default">Default</option>
            <option value="clean">Clean</option>
          </select>
          <input
            v-if="publishPreset === 'default'"
            id="publish-draft-chapter-title"
            class="history-search"
            data-testid="publish-draft-chapter-title"
            type="text"
            v-model="chapterTitle"
            placeholder="Chapter title (optional)"
          />
          <div class="publish-stats" data-testid="publish-draft-stats">
            chars: {{ publishDraftStats.char_count }} | chars(no-ws): {{ publishDraftStats.char_count_no_ws }} |
            lines: {{ publishDraftStats.line_count }}
          </div>
          <div class="publish-actions">
            <button
              class="export-button"
              type="button"
              data-testid="copy-publish-draft"
              @click="copyPublishDraft"
            >
              Copy publish draft
            </button>
            <button
              class="export-button"
              type="button"
              data-testid="copy-clean-normalized"
              @click="copyCleanNormalized"
            >
              Copy clean normalized
            </button>
          </div>
        </div>
        <p v-if="publishError" class="snapshot-error">Error: {{ publishError }}</p>
      </div>

      <div class="meta-row">
        <span>Task ID: {{ result.snapshot.task_id }}</span>
        <span v-if="result.snapshot.snapshot_sha256">SHA: {{ result.snapshot.snapshot_sha256 }}</span>
      </div>

      <div class="panel">
        <h4>Prompt Blocks</h4>
        <p v-if="!result.snapshot.meta.prompt_blocks_result">No prompt blocks found.</p>
        <div v-else>
          <p>Blocks: {{ result.snapshot.meta.prompt_blocks_result.blocks?.length ?? 0 }}</p>
          <details>
            <summary>Show blocks JSON</summary>
            <pre>{{ formatJson(result.snapshot.meta.prompt_blocks_result) }}</pre>
          </details>
        </div>
      </div>

      <div class="panel">
        <h4>Payload v3</h4>
        <details>
          <summary>Show payload</summary>
          <pre>{{ formatJson(result.snapshot.payload_v3) }}</pre>
        </details>
      </div>

      <div class="panel">
        <h4>Rendered</h4>
        <details>
          <summary>Show rendered</summary>
          <pre>{{ formatJson(result.snapshot.rendered) }}</pre>
        </details>
      </div>

      <div class="panel">
        <h4>Generation Result</h4>
        <p v-if="!result.snapshot.rendered.generation_result" class="placeholder">N/A</p>
        <pre v-else>{{ formatJson(result.snapshot.rendered.generation_result) }}</pre>
      </div>

      <div class="panel">
        <h4>Evaluation Preview</h4>
        <p v-if="!result.snapshot.rendered.evaluation_preview" class="placeholder">N/A</p>
        <pre v-else>{{ formatJson(result.snapshot.rendered.evaluation_preview) }}</pre>
      </div>

      <div class="panel">
        <h4>Revision Suggestions</h4>
        <p v-if="!hasRevisionSuggestions" class="placeholder">N/A</p>
        <ul v-else class="hint-list">
          <li v-for="(item, index) in revisionSuggestionsList" :key="index">
            {{ item }}
          </li>
        </ul>
      </div>

      <div class="panel">
        <h4>Evaluator Hints</h4>
        <p v-if="!hasEvaluatorHints" class="placeholder">N/A</p>
        <ul v-else class="hint-list">
          <li v-for="(item, index) in evaluatorHintsList" :key="index">
            {{ item }}
          </li>
        </ul>
      </div>

      <div class="panel">
        <h4>Next-Gen Loop</h4>
        <p class="placeholder" data-testid="next-gen-status">{{ nextGenStatusText }}</p>
      </div>

      <div class="panel">
        <h4>Revision Checklist</h4>
        <p v-if="!result.snapshot?.sha256" class="placeholder">N/A</p>
        <button
          v-else
          class="export-button"
          type="button"
          data-testid="copy-revision-checklist"
          @click="copyRevisionChecklist"
        >
          Copy revision checklist
        </button>
        <p v-if="revisionChecklistError" class="snapshot-error">Error: {{ revisionChecklistError }}</p>
      </div>

      <div class="panel">
        <h4>Revision Prompt</h4>
        <p v-if="!result.snapshot?.sha256" class="placeholder">N/A</p>
        <button
          v-else
          class="export-button"
          type="button"
          data-testid="copy-revision-prompt"
          @click="copyRevisionPrompt"
        >
          Copy revision prompt
        </button>
        <div class="publish-row">
          <label class="history-label" for="revision-style-guide">Style Guide</label>
          <input
            id="revision-style-guide"
            class="history-search"
            data-testid="revision-style-guide"
            type="text"
            v-model="revisionStyleGuide"
            placeholder="Style guide (optional)"
          />
          <label class="history-label" for="revision-persona-guardrails">Persona Guardrails</label>
          <input
            id="revision-persona-guardrails"
            class="history-search"
            data-testid="revision-persona-guardrails"
            type="text"
            v-model="revisionPersonaGuardrails"
            placeholder="Persona guardrails (optional)"
          />
        </div>
        <p v-if="revisionPromptError" class="snapshot-error">Error: {{ revisionPromptError }}</p>
      </div>

      <div class="panel">
        <h4>Publish + Revision Bundle</h4>
        <p v-if="!result.snapshot?.sha256" class="placeholder">N/A</p>
        <button
          v-else
          class="export-button"
          type="button"
          data-testid="copy-bundle-publish-revision"
          @click="copyBundlePublishRevision"
        >
          Copy bundle
        </button>
        <p v-if="bundleError" class="snapshot-error">Error: {{ bundleError }}</p>
      </div>
    </div>
  </section>
</template>

<script>
import { computed, onMounted, ref, watch } from "vue";
import {
  consumeSnapshot,
  getIndexCacheState,
  getSnapshotCacheState,
  listSnapshots,
  loadSnapshotById,
  resetSnapshotIndexCache,
} from "../../services/writingdesk/snapshot_consume_api";

export default {
  name: "SnapshotViewer",
  props: {
    snapshot: {
      type: Object,
      required: true,
    },
  },
  setup(props) {
    const currentSnapshot = ref(props.snapshot);
    const result = computed(() => consumeSnapshot(currentSnapshot.value));
    const snapshots = ref([]);
    const selectedId = ref("");
    const searchQuery = ref("");
    const listLoading = ref(true);
    const listError = ref("");
    const viewError = ref("");
    const selectedLoadBlocked = ref(false);
    const indexRefreshedAt = ref("");
    const selectedLoadedAt = ref("");
    const latestIdAtSelection = ref("");
    const autoMode = ref("off");
    const copyError = ref("");
    const publishError = ref("");
    const publishPreset = ref("default");
    const chapterTitle = ref("");
    const revisionChecklistError = ref("");
    const revisionPromptError = ref("");
    const revisionStyleGuide = ref("");
    const revisionPersonaGuardrails = ref("");
    const bundleError = ref("");
    const pinnedSnapshot = ref(null);
    const diffAId = ref("");
    const diffBId = ref("");
    const diffSnapshotA = ref(null);
    const diffSnapshotB = ref(null);
    const diffError = ref("");
    const isLatestSelected = computed(() => {
      if (!selectedId.value || snapshots.value.length === 0) {
        return false;
      }
      return selectedId.value === snapshots.value[0]?.snapshot_id;
    });
    const showReadLatestWarning = computed(() => {
      if (!selectedId.value || snapshots.value.length === 0) {
        return false;
      }
      return !isLatestSelected.value;
    });
    const isSelectedPinned = computed(() => {
      if (!pinnedSnapshot.value || !selectedId.value) {
        return false;
      }
      return pinnedSnapshot.value.snapshot_id === selectedId.value;
    });
    const isEmptyObject = (value) => {
      if (!value || typeof value !== "object") {
        return false;
      }
      return Object.keys(value).length === 0;
    };
    const isPlaceholderSnapshot = (snapshot) => {
      if (!snapshot || typeof snapshot !== "object") {
        return false;
      }
      const data = snapshot;
      const keys = Object.keys(data);
      const expectedKeys = ["task_id", "payload_v3", "rendered", "meta"];
      if (keys.length !== expectedKeys.length) {
        return false;
      }
      for (const key of expectedKeys) {
        if (!(key in data)) {
          return false;
        }
      }
      return (
        isEmptyObject(data.payload_v3) &&
        isEmptyObject(data.rendered) &&
        isEmptyObject(data.meta)
      );
    };
    const selectedIs404 = computed(() => {
      if (!selectedId.value || !selectedLoadedAt.value) {
        return false;
      }
      return selectedLoadBlocked.value;
    });
    const latestExists = computed(() => !!latestSnapshotId.value);
    const indexRefreshedAfterSelection = computed(() => {
      if (!indexRefreshedAt.value || !selectedLoadedAt.value) {
        return false;
      }
      const indexTime = Date.parse(indexRefreshedAt.value);
      const selectedTime = Date.parse(selectedLoadedAt.value);
      if (Number.isNaN(indexTime) || Number.isNaN(selectedTime)) {
        return false;
      }
      return indexTime > selectedTime;
    });
    const latestChangedAfterSelection = computed(() => {
      if (!latestIdAtSelection.value || !latestSnapshotId.value) {
        return false;
      }
      return latestSnapshotId.value !== latestIdAtSelection.value;
    });
    const indexDrift = computed(() => {
      return (
        indexRefreshedAfterSelection.value &&
        latestChangedAfterSelection.value &&
        latestExists.value
      );
    });
    const shouldSuggestAutoMode = computed(() => {
      if (autoMode.value !== "suggest") {
        return false;
      }
      if (!selectedId.value || isLatestSelected.value) {
        return false;
      }
      if (isSelectedPinned.value) {
        return false;
      }
      return indexDrift.value;
    });
    const decisionReason = computed(() => {
      if (isSelectedPinned.value) {
        return "suppressed_pinned";
      }
      if (selectedIs404.value) {
        return "selected_missing";
      }
      if (indexDrift.value) {
        return "index_drift";
      }
      return "none";
    });
    const shouldSuggestFallback = computed(() => {
      if (!selectedId.value || isLatestSelected.value) {
        return false;
      }
      if (selectedIs404.value) {
        return true;
      }
      return indexRefreshedAfterSelection.value && latestExists.value;
    });
    const indexCacheState = computed(() => {
      void snapshots.value;
      return getIndexCacheState();
    });
    const snapshotCacheState = computed(() => {
      void currentSnapshot.value;
      return getSnapshotCacheState(selectedId.value);
    });

    const loadSnapshot = async (snapshotId) => {
      viewError.value = "";
      selectedLoadBlocked.value = false;
      try {
        const snapshot = await loadSnapshotById(snapshotId);
        if (snapshot?.snapshot_id && snapshot.snapshot_id !== snapshotId) {
          viewError.value = "snapshot_identity_mismatch";
          selectedLoadBlocked.value = true;
          selectedLoadedAt.value = new Date().toISOString();
          return;
        }
        if (isPlaceholderSnapshot(snapshot)) {
          viewError.value = "missing_snapshot";
          selectedLoadBlocked.value = true;
          selectedLoadedAt.value = new Date().toISOString();
          return;
        }
        const consumed = consumeSnapshot(snapshot);
        if (!consumed.ok) {
          viewError.value = consumed.error;
          selectedLoadBlocked.value = true;
          selectedLoadedAt.value = new Date().toISOString();
          return;
        }
        currentSnapshot.value = snapshot;
        selectedLoadedAt.value = new Date().toISOString();
      } catch (err) {
        selectedLoadBlocked.value = true;
        viewError.value = err instanceof Error ? err.message : "missing_snapshot";
      }
    };

    const loadDiffSnapshot = async (snapshotId, target) => {
      diffError.value = "";
      try {
        const snapshot = await loadSnapshotById(snapshotId);
        target.value = snapshot;
      } catch (err) {
        diffError.value = err instanceof Error ? err.message : "missing_snapshot";
        target.value = null;
      }
    };

    const loadHistory = async () => {
      listLoading.value = true;
      listError.value = "";
      try {
        const items = await listSnapshots({ forceRefresh: true });
        snapshots.value = items;
        indexRefreshedAt.value = items.length > 0 ? new Date().toISOString() : "";
        if (items.length > 0) {
          const nextSelected =
            selectedId.value && items.some((item) => item.snapshot_id === selectedId.value)
              ? selectedId.value
              : items[0].snapshot_id;
          selectedId.value = nextSelected;
          if (!diffAId.value || !items.some((item) => item.snapshot_id === diffAId.value)) {
            diffAId.value = items[0].snapshot_id;
          }
          if (!diffBId.value || !items.some((item) => item.snapshot_id === diffBId.value)) {
            diffBId.value = items[1]?.snapshot_id ?? items[0].snapshot_id;
          }
        }
      } catch (err) {
        listError.value = err instanceof Error ? err.message : "missing_index";
        indexRefreshedAt.value = "";
      } finally {
        listLoading.value = false;
      }
    };

    const refreshHistory = async () => {
      resetSnapshotIndexCache();
      await loadHistory();
    };
    const jumpToLatest = () => {
      if (snapshots.value.length === 0) {
        return;
      }
      selectedId.value = snapshots.value[0].snapshot_id;
    };
    const enableAutoMode = () => {
      autoMode.value = "suggest";
    };
    const ignoreAutoMode = () => {
      autoMode.value = "off";
    };

    onMounted(() => {
      loadHistory();
    });

    watch(selectedId, (value) => {
      if (!value) {
        return;
      }
      latestIdAtSelection.value = latestSnapshotId.value;
      loadSnapshot(value);
    });
    watch(diffAId, (value) => {
      if (!value) {
        return;
      }
      loadDiffSnapshot(value, diffSnapshotA);
    });
    watch(diffBId, (value) => {
      if (!value) {
        return;
      }
      loadDiffSnapshot(value, diffSnapshotB);
    });

    const normalizeField = (value) => {
      if (!value) {
        return "";
      }
      if (typeof value === "string") {
        return value;
      }
      if (typeof value === "object" && typeof value.text === "string") {
        return value.text;
      }
      return JSON.stringify(value, null, 2);
    };

    const buildLineDiff = (left, right) => {
      if (!left || !right) {
        return [];
      }
      const leftLines = left.split("\n");
      const rightLines = right.split("\n");
      const max = Math.max(leftLines.length, rightLines.length);
      const out = [];
      for (let i = 0; i < max; i += 1) {
        const l = leftLines[i] ?? "";
        const r = rightLines[i] ?? "";
        if (l === r) {
          out.push(`  ${l}`);
        } else {
          if (l) {
            out.push(`- ${l}`);
          }
          if (r) {
            out.push(`+ ${r}`);
          }
        }
      }
      return out;
    };

    const generationDiffLines = computed(() => {
      const left = diffSnapshotA.value?.rendered?.generation_result;
      const right = diffSnapshotB.value?.rendered?.generation_result;
      return buildLineDiff(normalizeField(left), normalizeField(right));
    });

    const evaluationDiffLines = computed(() => {
      const left = diffSnapshotA.value?.rendered?.evaluation_preview;
      const right = diffSnapshotB.value?.rendered?.evaluation_preview;
      return buildLineDiff(normalizeField(left), normalizeField(right));
    });
    const diffSummaryText = computed(() => {
      if (generationDiffLines.value.length === 0) {
        return "N/A";
      }
      const added = generationDiffLines.value.filter((line) => line.startsWith("+ ")).length;
      const removed = generationDiffLines.value.filter((line) => line.startsWith("- ")).length;
      const changed = Math.min(added, removed);
      return `+${added}  -${removed}  ~${changed}`;
    });

    const diffUnavailable = computed(() => {
      return (
        listLoading.value ||
        !!listError.value ||
        !!diffError.value ||
        snapshots.value.length === 0
      );
    });
    const diffSwapDisabled = computed(() => {
      return !diffAId.value || !diffBId.value || snapshots.value.length < 2;
    });
    const comparePinnedDisabled = computed(() => {
      if (!pinnedSnapshot.value || !selectedId.value) {
        return true;
      }
      const pinId = pinnedSnapshot.value.snapshot_id;
      if (!pinId) {
        return true;
      }
      const ids = snapshots.value.map((item) => item.snapshot_id);
      return !ids.includes(pinId) || !ids.includes(selectedId.value);
    });
    const latestSnapshotId = computed(() => snapshots.value[0]?.snapshot_id || "");
    const diffLatestDisabled = computed(() => {
      if (!selectedId.value || snapshots.value.length === 0) {
        return true;
      }
      return selectedId.value === latestSnapshotId.value;
    });
    const filteredSnapshots = computed(() => {
      if (!searchQuery.value) {
        return snapshots.value;
      }
      const keyword = searchQuery.value.toLowerCase();
      return snapshots.value.filter((item) => {
        const id = String(item.snapshot_id || "").toLowerCase();
        const sha = String(item.sha8 || item.snapshot_sha256 || "").slice(0, 8).toLowerCase();
        const path = String(item.relative_path || "").toLowerCase();
        return id.includes(keyword) || sha.includes(keyword) || path.includes(keyword);
      });
    });
    watch(filteredSnapshots, (items) => {
      if (!items.length) {
        return;
      }
      if (!selectedId.value || !items.some((item) => item.snapshot_id === selectedId.value)) {
        selectedId.value = items[0].snapshot_id;
      }
    });
    const pinGenerationResult = computed(() => {
      if (!pinnedSnapshot.value) {
        return "N/A";
      }
      const result = normalizeField(pinnedSnapshot.value.generation_result);
      return result.length > 400 ? `${result.slice(0, 400)}…` : result || "N/A";
    });
    const selectedRelativePath = computed(() => {
      if (!selectedId.value) {
        return "";
      }
      const entry = snapshots.value.find((item) => item.snapshot_id === selectedId.value);
      return entry?.relative_path ?? "";
    });
    const isMacOS = computed(() => {
      if (typeof navigator === "undefined") {
        return false;
      }
      return navigator.platform?.toLowerCase().includes("mac") ?? false;
    });
    const openInFinderHint = computed(() => {
      if (!selectedRelativePath.value) {
        return "";
      }
      return `open -R \"PROJECT_ROOT/${selectedRelativePath.value}\"`;
    });
    const selectedHistoryEntry = computed(() => {
      if (!selectedId.value) {
        return null;
      }
      return snapshots.value.find((item) => item.snapshot_id === selectedId.value) ?? null;
    });
    const selectedHistoryLine1 = computed(() => {
      const entry = selectedHistoryEntry.value;
      if (!entry) {
        return "N/A";
      }
      const sha8 = entry.sha8 || String(entry.snapshot_sha256 || "").slice(0, 8);
      return `${entry.snapshot_id} | ${sha8}`;
    });
    const selectedHistoryLine2 = computed(() => {
      const entry = selectedHistoryEntry.value;
      if (!entry) {
        return "N/A";
      }
      const producer = entry.producer_task_id || "N/A";
      const createdAt = entry.created_at || "N/A";
      return `${producer} | ${createdAt}`;
    });
    const formatHistoryLabel = (item) => {
      const producer = item.producer_task_id || "N/A";
      const createdAt = item.created_at || "N/A";
      const sha8 = item.sha8 || String(item.snapshot_sha256 || "").slice(0, 8);
      return `${item.snapshot_id} | ${sha8}\n${producer} | ${createdAt}`;
    };

    const copyPath = async () => {
      copyError.value = "";
      if (!selectedRelativePath.value) {
        copyError.value = "missing_path";
        return;
      }
      if (!navigator?.clipboard?.writeText) {
        copyError.value = "clipboard_unavailable";
        return;
      }
      try {
        await navigator.clipboard.writeText(selectedRelativePath.value);
      } catch (err) {
        copyError.value = err instanceof Error ? err.message : "clipboard_error";
      }
    };
    const copyOpenHint = async () => {
      copyError.value = "";
      if (!openInFinderHint.value) {
        copyError.value = "missing_path";
        return;
      }
      if (!navigator?.clipboard?.writeText) {
        copyError.value = "clipboard_unavailable";
        return;
      }
      try {
        await navigator.clipboard.writeText(openInFinderHint.value);
      } catch (err) {
        copyError.value = err instanceof Error ? err.message : "clipboard_error";
      }
    };
    const formatLine = (label, value) => {
      const text = normalizeField(value);
      return `${label}: ${text || "N/A"}`;
    };
    const getEvaluationPreview = (rendered) => {
      const preview = rendered?.evaluation_preview;
      return preview && typeof preview === "object" ? preview : {};
    };
    const normalizeChecklistItems = (items) => {
      if (!Array.isArray(items)) {
        return [];
      }
      return items
        .map((item) => String(item ?? "").trim())
        .filter((item) => item.length > 0);
    };
    const getRevisionSuggestions = (rendered) => {
      const preview = getEvaluationPreview(rendered);
      return normalizeChecklistItems(preview.revision_checklist ?? preview.revision_suggestions);
    };
    const getEvaluatorHints = (rendered) => {
      const preview = getEvaluationPreview(rendered);
      return normalizeChecklistItems(preview.evaluator_hints);
    };
    const buildRevisionMetaLines = (snapshotId, evaluationHash) => {
      return [
        `revision_meta.snapshot_id: ${snapshotId || "N/A"}`,
        `revision_meta.evaluation_hash: ${evaluationHash || "N/A"}`,
        "revision_meta.next_gen_candidate: false",
      ];
    };
    const buildExportContent = (snapshot) => {
      const revisionList = getRevisionSuggestions({
        evaluation_preview: snapshot.evaluation_preview,
      });
      const evaluatorList = getEvaluatorHints({
        evaluation_preview: snapshot.evaluation_preview,
      });
      return [
        `snapshot_id: ${snapshot.snapshot_id ?? "N/A"}`,
        `snapshot_sha256: ${snapshot.snapshot_sha256 ?? "N/A"}`,
        formatLine("generation_result", snapshot.generation_result),
        formatLine("evaluation_preview", snapshot.evaluation_preview),
        `revision_suggestions: ${
          revisionList.length
            ? revisionList.join(" | ")
            : "N/A"
        }`,
        `evaluator_hints: ${
          evaluatorList.length
            ? evaluatorList.join(" | ")
            : "N/A"
        }`,
        "",
      ].join("\n");
    };
    const exportSnapshot = () => {
      if (!result.value.ok) {
        return;
      }
      const rendered = result.value.snapshot.rendered ?? {};
      const exportPayload = {
        snapshot_id: result.value.snapshot.snapshot_id,
        snapshot_sha256: result.value.snapshot.snapshot_sha256,
        generation_result: rendered.generation_result,
        evaluation_preview: rendered.evaluation_preview,
        revision_suggestions: getRevisionSuggestions(rendered),
        evaluator_hints: getEvaluatorHints(rendered),
      };
      const content = buildExportContent(exportPayload);
      const blob = new Blob([content], { type: "text/plain;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = `snapshot_${exportPayload.snapshot_id}.txt`;
      link.click();
      URL.revokeObjectURL(url);
    };

    const buildDefaultPublishDraft = (snapshotId, snapshotSha, rendered, titleInput) => {
      const generation = normalizeField(rendered?.generation_result);
      const evaluation = normalizeField(rendered?.evaluation_preview);
      const revisionList = getRevisionSuggestions(rendered);
      const evaluatorList = getEvaluatorHints(rendered);
      const revisionText =
        revisionList.length ? revisionList.join("\n") : "N/A";
      const evaluatorText =
        evaluatorList.length ? evaluatorList.join("\n") : "N/A";
      const trimmedTitle = typeof titleInput === "string" ? titleInput.trim() : "";
      const titleLine = trimmedTitle ? `# ${trimmedTitle}` : "";

      return [
        "# Draft",
        `snapshot_id: ${snapshotId || "N/A"}`,
        `snapshot_sha256: ${snapshotSha || "N/A"}`,
        "---",
        "## Content",
        ...(titleLine ? [titleLine] : []),
        generation || "N/A",
        "---",
        "## Evaluation",
        evaluation || "N/A",
        "---",
        "## Revision Hints",
        revisionText,
        evaluatorText,
      ].join("\n");
    };
    const buildCleanPublishDraft = (rendered) => {
      const generation = normalizeField(rendered?.generation_result);
      return generation || "N/A";
    };

    const normalizeCleanDraft = (text) => {
      const normalized = String(text || "")
        .replace(/\r\n/g, "\n")
        .replace(/\n{3,}/g, "\n\n");
      return normalized.replace(/^\s*\n+/, "").replace(/\n+\s*$/, "");
    };

    const publishDraftText = computed(() => {
      if (!result.value.ok) {
        return "";
      }
      const rendered = result.value.snapshot.rendered ?? {};
      const snapshotId = selectedId.value || result.value.snapshot.snapshot_id || "";
      const snapshotSha = result.value.snapshot.snapshot_sha256 ?? "";
      return publishPreset.value === "clean"
        ? buildCleanPublishDraft(rendered)
        : buildDefaultPublishDraft(snapshotId, snapshotSha, rendered, chapterTitle.value);
    });

    const publishDraftStats = computed(() => {
      const text = publishDraftText.value ?? "";
      return {
        char_count: text.length,
        char_count_no_ws: text.replace(/\s+/g, "").length,
        line_count: text.split(/\r?\n/).length,
      };
    });

    const copyPublishDraft = async () => {
      publishError.value = "";
      if (!result.value.ok) {
        return;
      }
      if (!navigator?.clipboard?.writeText) {
        publishError.value = "clipboard_unavailable";
        return;
      }
      const draftText = publishDraftText.value;
      try {
        await navigator.clipboard.writeText(draftText);
      } catch (err) {
        publishError.value = err instanceof Error ? err.message : "clipboard_error";
      }
    };

    const copyCleanNormalized = async () => {
      publishError.value = "";
      if (!result.value.ok) {
        return;
      }
      if (!navigator?.clipboard?.writeText) {
        publishError.value = "clipboard_unavailable";
        return;
      }
      const rendered = result.value.snapshot.rendered ?? {};
      const cleanText = buildCleanPublishDraft(rendered);
      const normalized = normalizeCleanDraft(cleanText);
      try {
        await navigator.clipboard.writeText(normalized);
      } catch (err) {
        publishError.value = err instanceof Error ? err.message : "clipboard_error";
      }
    };

    const pinSnapshot = () => {
      if (!result.value.ok) {
        return;
      }
      const rendered = result.value.snapshot.rendered ?? {};
      const pinId = selectedId.value || result.value.snapshot.snapshot_id || "N/A";
      pinnedSnapshot.value = {
        snapshot_id: pinId,
        snapshot_sha256: result.value.snapshot.snapshot_sha256 ?? "N/A",
        generation_result: rendered.generation_result,
      };
    };

    const unpinSnapshot = () => {
      pinnedSnapshot.value = null;
    };
    const compareWithPinned = () => {
      if (comparePinnedDisabled.value) {
        return;
      }
      const pinId = pinnedSnapshot.value.snapshot_id;
      diffAId.value = pinId;
      diffBId.value = selectedId.value;
    };
    const compareWithLatest = () => {
      if (diffLatestDisabled.value) {
        return;
      }
      const latestId = latestSnapshotId.value;
      diffAId.value = selectedId.value;
      diffBId.value = latestId;
    };
    const swapDiffAB = () => {
      if (diffSwapDisabled.value) {
        return;
      }
      const nextA = diffBId.value;
      const nextB = diffAId.value;
      diffAId.value = nextA;
      diffBId.value = nextB;
    };
    const hasRevisionSuggestions = computed(() => {
      if (!result.value.ok) {
        return false;
      }
      return getRevisionSuggestions(result.value.snapshot.rendered ?? {}).length > 0;
    });
    const hasEvaluatorHints = computed(() => {
      if (!result.value.ok) {
        return false;
      }
      return getEvaluatorHints(result.value.snapshot.rendered ?? {}).length > 0;
    });
    const revisionSuggestionsList = computed(() => {
      if (!result.value.ok) {
        return [];
      }
      return getRevisionSuggestions(result.value.snapshot.rendered ?? {});
    });
    const evaluatorHintsList = computed(() => {
      if (!result.value.ok) {
        return [];
      }
      return getEvaluatorHints(result.value.snapshot.rendered ?? {});
    });
    const nextGenStatusText = computed(() => {
      if (!result.value.ok) {
        return "N/A";
      }
      return result.value.snapshot.next_gen_seed?.enabled
        ? "Next-Gen Loop: invalid enabled state in P7"
        : "Next-Gen Loop: disabled (P7 phase)";
    });

    const buildChecklistSection = (title, items) => {
      const cleaned = normalizeChecklistItems(items);
      const lines = cleaned.length ? cleaned.map((item) => `- [ ] ${item}`) : ["- [ ] N/A"];
      return [title, ...lines].join("\n");
    };

    const buildRevisionChecklist = (snapshotId, evaluationHash, rendered) => {
      const suggestions = getRevisionSuggestions(rendered);
      const hints = getEvaluatorHints(rendered);
      return [
        "# Revision Checklist",
        `snapshot_id: ${snapshotId || "N/A"}`,
        ...buildRevisionMetaLines(snapshotId, evaluationHash),
        "---",
        buildChecklistSection("## Suggestions", suggestions),
        "---",
        buildChecklistSection("## Evaluator Hints", hints),
      ].join("\n");
    };

    const buildRevisionPrompt = (snapshotId, evaluationHash, rendered, styleGuideInput, personaGuardrailsInput) => {
      const suggestions = getRevisionSuggestions(rendered);
      const hints = getEvaluatorHints(rendered);
      const checklistItems = [...suggestions, ...hints];
      const checklistLines =
        checklistItems.length > 0 ? checklistItems.map((item) => `- ${item}`) : ["- N/A"];
      const styleGuide =
        typeof styleGuideInput === "string" && styleGuideInput.trim().length
          ? styleGuideInput.trim()
          : "N/A";
      const personaGuardrails =
        typeof personaGuardrailsInput === "string" && personaGuardrailsInput.trim().length
          ? personaGuardrailsInput.trim()
          : "N/A";
      return [
        "# Revision Prompt",
        `snapshot_id: ${snapshotId || "N/A"}`,
        ...buildRevisionMetaLines(snapshotId, evaluationHash),
        "---",
        "You are an editor. Rewrite the draft to address the checklist below.",
        "Constraints: keep meaning, improve clarity, do not add new plot points.",
        `Style Guide: ${styleGuide}`,
        `Persona Guardrails: ${personaGuardrails}`,
        "---",
        "Checklist:",
        ...checklistLines,
      ].join("\n");
    };

    const copyRevisionChecklist = async () => {
      revisionChecklistError.value = "";
      if (!result.value.ok) {
        return;
      }
      if (!navigator?.clipboard?.writeText) {
        revisionChecklistError.value = "clipboard_unavailable";
        return;
      }
      const rendered = result.value.snapshot.rendered ?? {};
      const snapshotId = selectedId.value || result.value.snapshot.snapshot_id || "";
      const evaluationHash = result.value.snapshot.meta?.evaluation_hash ?? "";
      const checklistText = buildRevisionChecklist(snapshotId, evaluationHash, rendered);
      try {
        await navigator.clipboard.writeText(checklistText);
      } catch (err) {
        revisionChecklistError.value = err instanceof Error ? err.message : "clipboard_error";
      }
    };

    const copyRevisionPrompt = async () => {
      revisionPromptError.value = "";
      if (!result.value.ok) {
        return;
      }
      if (!navigator?.clipboard?.writeText) {
        revisionPromptError.value = "clipboard_unavailable";
        return;
      }
      const rendered = result.value.snapshot.rendered ?? {};
      const snapshotId = selectedId.value || result.value.snapshot.snapshot_id || "";
      const evaluationHash = result.value.snapshot.meta?.evaluation_hash ?? "";
      const promptText = buildRevisionPrompt(
        snapshotId,
        evaluationHash,
        rendered,
        revisionStyleGuide.value,
        revisionPersonaGuardrails.value,
      );
      try {
        await navigator.clipboard.writeText(promptText);
      } catch (err) {
        revisionPromptError.value = err instanceof Error ? err.message : "clipboard_error";
      }
    };

    const copyBundlePublishRevision = async () => {
      bundleError.value = "";
      if (!result.value.ok) {
        return;
      }
      if (!navigator?.clipboard?.writeText) {
        bundleError.value = "clipboard_unavailable";
        return;
      }
      const rendered = result.value.snapshot.rendered ?? {};
      const snapshotId = selectedId.value || result.value.snapshot.snapshot_id || "";
      const evaluationHash = result.value.snapshot.meta?.evaluation_hash ?? "";
      const publishText = publishDraftText.value;
      const revisionText = buildRevisionPrompt(
        snapshotId,
        evaluationHash,
        rendered,
        revisionStyleGuide.value,
        revisionPersonaGuardrails.value,
      );
      const bundleText = [
        "# Bundle",
        "---",
        "## Publish Draft",
        publishText,
        "---",
        "## Revision Prompt",
        revisionText,
      ].join("\n");
      try {
        await navigator.clipboard.writeText(bundleText);
      } catch (err) {
        bundleError.value = err instanceof Error ? err.message : "clipboard_error";
      }
    };
    const formatJson = (value) => JSON.stringify(value ?? {}, null, 2);

    return {
      result,
      snapshots,
      selectedId,
      searchQuery,
      filteredSnapshots,
      formatHistoryLabel,
      listLoading,
      listError,
      indexRefreshedAt,
      indexCacheState,
      selectedHistoryLine1,
      selectedHistoryLine2,
      viewError,
      isLatestSelected,
      latestSnapshotId,
      refreshHistory,
      jumpToLatest,
      showReadLatestWarning,
      shouldSuggestAutoMode,
      selectedIs404,
      indexDrift,
      isSelectedPinned,
      decisionReason,
      shouldSuggestFallback,
      snapshotCacheState,
      autoMode,
      enableAutoMode,
      ignoreAutoMode,
      selectedRelativePath,
      copyPath,
      copyOpenHint,
      openInFinderHint,
      isMacOS,
      copyError,
      publishError,
      publishPreset,
      chapterTitle,
      publishDraftStats,
      revisionChecklistError,
      revisionPromptError,
      revisionStyleGuide,
      revisionPersonaGuardrails,
      revisionSuggestionsList,
      evaluatorHintsList,
      nextGenStatusText,
      bundleError,
      diffAId,
      diffBId,
      generationDiffLines,
      evaluationDiffLines,
      diffSummaryText,
      diffUnavailable,
      diffSwapDisabled,
      diffLatestDisabled,
      comparePinnedDisabled,
      pinnedSnapshot,
      pinSnapshot,
      unpinSnapshot,
      compareWithPinned,
      compareWithLatest,
      swapDiffAB,
      pinGenerationResult,
      exportSnapshot,
      copyPublishDraft,
      copyCleanNormalized,
      copyRevisionChecklist,
      copyRevisionPrompt,
      copyBundlePublishRevision,
      hasRevisionSuggestions,
      hasEvaluatorHints,
      formatJson,
    };
  },
};
</script>

<style scoped>
.snapshot-viewer {
  border: 1px solid #e0e0e0;
  border-radius: 12px;
  padding: 16px;
  background: #f8f8f6;
  color: #1d1d1d;
  font-family: "Noto Sans SC", "Inter", sans-serif;
}

.snapshot-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.subtitle {
  margin: 4px 0 0;
  font-size: 12px;
  color: #6b6b6b;
}

.snapshot-error {
  padding: 8px 12px;
  background: #ffe9e2;
  color: #9b3b1f;
  border-radius: 8px;
  font-size: 12px;
}

.snapshot-body {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.meta-row {
  font-size: 12px;
  color: #444;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.panel {
  border: 1px solid #dedede;
  border-radius: 10px;
  padding: 12px;
  background: #ffffff;
}

.panel h4 {
  margin: 0 0 8px;
  font-size: 14px;
}

pre {
  white-space: pre-wrap;
  font-family: "Courier New", monospace;
  font-size: 12px;
  margin: 8px 0 0;
}

.placeholder {
  margin: 0;
  font-size: 12px;
  color: #8a8a8a;
}

.history-row {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.history-label {
  font-size: 12px;
  color: #5a5a5a;
}

.history-row select {
  padding: 6px 8px;
  border-radius: 6px;
  border: 1px solid #d0d0d0;
  font-size: 12px;
  background: #fff;
}

.history-search {
  padding: 6px 8px;
  border-radius: 6px;
  border: 1px solid #d0d0d0;
  font-size: 12px;
}

.publish-row {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.publish-row select {
  padding: 6px 8px;
  border-radius: 6px;
  border: 1px solid #d0d0d0;
  font-size: 12px;
  background: #fff;
}

.publish-stats {
  font-size: 12px;
  color: #5a5a5a;
}

.publish-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.refresh-button {
  padding: 6px 10px;
  border-radius: 6px;
  border: 1px solid #d0d0d0;
  font-size: 12px;
  background: #f2f2f2;
  color: #2b2b2b;
  cursor: pointer;
}

.refresh-button:hover {
  background: #e8e8e8;
}

.path-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.path-text {
  font-size: 12px;
  color: #2b2b2b;
  word-break: break-all;
}

.copy-button {
  padding: 4px 8px;
  border-radius: 6px;
  border: 1px solid #d0d0d0;
  font-size: 12px;
  background: #f2f2f2;
  color: #2b2b2b;
  cursor: pointer;
}

.copy-button:hover {
  background: #e8e8e8;
}

.diff-row {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.diff-selectors {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
  gap: 12px;
}

.diff-selectors select {
  width: 100%;
  padding: 6px 8px;
  border-radius: 6px;
  border: 1px solid #d0d0d0;
  font-size: 12px;
  background: #fff;
}

.diff-block {
  border-top: 1px dashed #e0e0e0;
  padding-top: 8px;
}

.diff-label {
  margin: 0 0 6px;
  font-size: 12px;
  color: #5a5a5a;
}

.pin-panel {
  border: 1px dashed #e0e0e0;
  padding: 8px;
  border-radius: 8px;
  margin-bottom: 8px;
  display: grid;
  gap: 8px;
}

.pin-row {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  color: #2b2b2b;
}

.pin-content pre {
  margin: 0;
}

.pin-label {
  margin: 0 0 4px;
  font-size: 12px;
  color: #5a5a5a;
}

.pin-button {
  padding: 6px 10px;
  border-radius: 6px;
  border: 1px solid #d0d0d0;
  font-size: 12px;
  background: #f2f2f2;
  color: #2b2b2b;
  cursor: pointer;
}

.pin-button:hover {
  background: #e8e8e8;
}

.export-button {
  padding: 6px 10px;
  border-radius: 6px;
  border: 1px solid #d0d0d0;
  font-size: 12px;
  background: #f2f2f2;
  color: #2b2b2b;
  cursor: pointer;
}

.export-button:hover {
  background: #e8e8e8;
}

.hint-list {
  margin: 0;
  padding-left: 18px;
  font-size: 12px;
  color: #2b2b2b;
  display: grid;
  gap: 6px;
}
</style>
