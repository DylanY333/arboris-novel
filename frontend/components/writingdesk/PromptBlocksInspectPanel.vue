<template>
  <section class="prompt-blocks-panel">
    <header class="panel-header">
      <div>
        <h3>Prompt Blocks Inspect</h3>
        <p class="panel-subtitle">Read-only view of prompt blocks.</p>
      </div>
      <button type="button" class="toggle" @click="isOpen = !isOpen">
        {{ isOpen ? "Hide" : "Show" }}
      </button>
    </header>

    <div v-if="!isOpen" class="panel-collapsed">
      <span>Inspect mode is off.</span>
      <span class="count">Blocks: {{ meta.count }}</span>
    </div>

    <div v-else class="panel-body">
      <div v-if="!result.ok" class="panel-empty">
        No prompt blocks found.
      </div>
      <div v-else>
        <div class="panel-meta">
          <span>Blocks: {{ meta.count }}</span>
          <span>Types: {{ meta.block_types?.join(", ") || "-" }}</span>
          <span>Source: {{ meta.source }}</span>
        </div>

        <ul class="block-list">
          <li v-for="(block, index) in blocks" :key="block.sha256 + '-' + index" class="block-item">
            <div class="block-header">
              <span class="block-type">{{ block.block_type }}</span>
              <span class="block-source">{{ block.source }}</span>
              <span class="block-sha">{{ block.sha256 }}</span>
            </div>
            <details class="block-content">
              <summary>Content</summary>
              <pre>{{ block.content }}</pre>
            </details>
          </li>
        </ul>
      </div>
    </div>
  </section>
</template>

<script>
import { computed, ref } from "vue";
import { inspectPromptBlocks } from "../../services/writingdesk/prompt_blocks_inspect_api";

export default {
  name: "PromptBlocksInspectPanel",
  props: {
    snapshot: {
      type: Object,
      required: true,
    },
  },
  setup(props) {
    const isOpen = ref(false);
    const result = computed(() => inspectPromptBlocks(props.snapshot));
    const blocks = computed(() => (result.value.ok ? result.value.blocks : []));
    const meta = computed(() => result.value.meta);

    return {
      isOpen,
      result,
      blocks,
      meta,
    };
  },
};
</script>

<style scoped>
.prompt-blocks-panel {
  border: 1px solid #e2e2e2;
  border-radius: 12px;
  padding: 16px;
  background: #f9f7f2;
  color: #1c1c1c;
  font-family: "Noto Sans SC", "Inter", sans-serif;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
}

.panel-header h3 {
  margin: 0;
  font-size: 18px;
}

.panel-subtitle {
  margin: 4px 0 0;
  color: #6b6b6b;
  font-size: 12px;
}

.toggle {
  border: 1px solid #1c1c1c;
  background: #ffffff;
  padding: 6px 10px;
  border-radius: 999px;
  cursor: pointer;
}

.panel-collapsed {
  margin-top: 12px;
  display: flex;
  justify-content: space-between;
  font-size: 12px;
  color: #5a5a5a;
}

.panel-body {
  margin-top: 16px;
}

.panel-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12px;
  color: #444;
  margin-bottom: 12px;
}

.block-list {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.block-item {
  border: 1px solid #dedede;
  border-radius: 10px;
  padding: 10px;
  background: #ffffff;
}

.block-header {
  display: grid;
  grid-template-columns: auto auto 1fr;
  gap: 8px;
  font-size: 12px;
  color: #303030;
  align-items: center;
}

.block-type {
  font-weight: 600;
  text-transform: uppercase;
}

.block-source {
  color: #7a4f00;
}

.block-sha {
  color: #6a6a6a;
  font-family: "Courier New", monospace;
  word-break: break-all;
}

.block-content {
  margin-top: 8px;
}

.block-content summary {
  cursor: pointer;
  font-weight: 600;
}

.block-content pre {
  white-space: pre-wrap;
  font-family: "Courier New", monospace;
  font-size: 12px;
  margin: 8px 0 0;
}

.panel-empty {
  font-size: 12px;
  color: #9a4d00;
  background: #fff0d6;
  padding: 8px;
  border-radius: 8px;
}
</style>
