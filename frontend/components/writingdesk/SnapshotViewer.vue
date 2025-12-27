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
      <div class="meta-row">
        <span>Task ID: {{ result.snapshot.task_id }}</span>
        <span v-if="result.snapshot.sha256">SHA: {{ result.snapshot.sha256 }}</span>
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
          <li v-for="(item, index) in result.snapshot.rendered.revision_suggestions" :key="index">
            {{ item }}
          </li>
        </ul>
      </div>

      <div class="panel">
        <h4>Evaluator Hints</h4>
        <p v-if="!hasEvaluatorHints" class="placeholder">N/A</p>
        <ul v-else class="hint-list">
          <li v-for="(item, index) in result.snapshot.rendered.evaluator_hints" :key="index">
            {{ item }}
          </li>
        </ul>
      </div>
    </div>
  </section>
</template>

<script>
import { computed } from "vue";
import { consumeSnapshot } from "../../services/writingdesk/snapshot_consume_api";

export default {
  name: "SnapshotViewer",
  props: {
    snapshot: {
      type: Object,
      required: true,
    },
  },
  setup(props) {
    const result = computed(() => consumeSnapshot(props.snapshot));
    const hasRevisionSuggestions = computed(() => {
      if (!result.value.ok) {
        return false;
      }
      const items = result.value.snapshot.rendered?.revision_suggestions;
      return Array.isArray(items) && items.length > 0;
    });
    const hasEvaluatorHints = computed(() => {
      if (!result.value.ok) {
        return false;
      }
      const items = result.value.snapshot.rendered?.evaluator_hints;
      return Array.isArray(items) && items.length > 0;
    });
    const formatJson = (value) => JSON.stringify(value ?? {}, null, 2);

    return {
      result,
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

.hint-list {
  margin: 0;
  padding-left: 18px;
  font-size: 12px;
  color: #2b2b2b;
  display: grid;
  gap: 6px;
}
</style>
