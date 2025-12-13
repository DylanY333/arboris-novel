<template>
  <div class="page">
    <h2>改寫助手</h2>
    <div class="card">
      <label class="field">
        原文
        <textarea v-model="sourceText" rows="6" placeholder="貼上欲改寫的片段"></textarea>
      </label>
      <div class="row">
        <label class="field">
          風格提示
          <input v-model="styleHint" type="text" placeholder="爽文/虐文/搞笑" />
        </label>
        <label class="field">
          候選數量
          <input v-model.number="nSuggestions" type="number" min="1" max="5" />
        </label>
      </div>
      <button :disabled="store.loading" @click="fetchSuggestions">
        {{ store.loading ? '生成中...' : '取得改寫建議' }}
      </button>
      <p v-if="store.error" class="error">{{ store.error }}</p>
    </div>

    <div class="suggestions" v-if="store.suggestions.length">
      <div v-for="suggestion in store.suggestions" :key="suggestion.id" class="card">
        <p class="badge">{{ suggestion.style || '建議' }}</p>
        <p>{{ suggestion.text }}</p>
        <small>{{ suggestion.reason }}</small>
        <button class="secondary" @click="apply(suggestion.id)">套用</button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRewriteStore } from '@/stores/rewrite'

const store = useRewriteStore()
const sourceText = ref('')
const styleHint = ref('')
const nSuggestions = ref(3)

const fetchSuggestions = async () => {
  if (!sourceText.value.trim()) return
  await store.fetchSuggestions({
    source_text: sourceText.value,
    style_hint: styleHint.value || undefined,
    n_suggestions: nSuggestions.value,
  })
}

const apply = async (id: string) => {
  await store.applySuggestion(id)
}
</script>

<style scoped>
.page {
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.card {
  background: #1f2937;
  padding: 12px;
  border-radius: 8px;
}
.field {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 12px;
  margin: 8px 0;
}
textarea,
input {
  width: 100%;
  background: #111827;
  color: #e5e7eb;
  border: 1px solid #374151;
  border-radius: 6px;
  padding: 8px;
}
button {
  padding: 8px 12px;
  border: none;
  border-radius: 6px;
  background: #2563eb;
  color: white;
  cursor: pointer;
}
.secondary {
  margin-top: 8px;
  background: #10b981;
}
.badge {
  display: inline-block;
  background: #7c3aed;
  color: white;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 12px;
  margin-bottom: 6px;
}
.error {
  color: #f87171;
}
.suggestions {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 12px;
}
</style>
