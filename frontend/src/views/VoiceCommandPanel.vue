<template>
  <div class="page">
    <h2>語音指令</h2>
    <div class="card">
      <div class="controls">
        <input v-model="transcript" type="text" placeholder="輸入語音轉寫文本" />
        <button @click="toggle">{{ voiceStore.listeningState === 'listening' ? '停止聆聽' : '開始聆聽' }}</button>
        <button @click="send">解析意圖</button>
      </div>
      <p class="hint">最小閉環：解析意圖後，若為改寫請輸入選區文本並取得候選。</p>
      <p v-if="voiceStore.error" class="error">{{ voiceStore.error }}</p>
    </div>

    <div class="card" v-if="voiceStore.lastIntent">
      <h4>最新意圖：{{ voiceStore.lastIntent.intent_type }}</h4>
      <pre>{{ JSON.stringify(voiceStore.lastIntent, null, 2) }}</pre>
    </div>

    <div class="card" v-if="voiceStore.lastIntent?.intent_type === 'rewrite_span'">
      <h4>改寫選區</h4>
      <textarea v-model="selectedText" rows="4" placeholder="貼上選取的正文片段"></textarea>
      <div class="controls">
        <input v-model="styleHint" type="text" placeholder="風格提示（可選）" />
        <button :disabled="rewriteStore.loading || !selectedText" @click="runRewrite">
          {{ rewriteStore.loading ? '生成中...' : '取得改寫候選' }}
        </button>
      </div>
      <p v-if="rewriteStore.error" class="error">{{ rewriteStore.error }}</p>
      <div class="suggestions" v-if="rewriteStore.suggestions.length">
        <div v-for="sug in rewriteStore.suggestions" :key="sug.id" class="sug">
          <p class="badge">{{ sug.style || '建議' }}</p>
          <p>{{ sug.text }}</p>
          <small>{{ sug.reason }}</small>
          <button class="secondary" :disabled="rewriteStore.loading" @click="apply(sug.id)">套用</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useVoiceStore } from '@/stores/voice'
import { useRewriteStore } from '@/stores/rewrite'

const voiceStore = useVoiceStore()
const rewriteStore = useRewriteStore()
const transcript = ref('')
const selectedText = ref('')
const styleHint = ref('')

const send = async () => {
  if (!transcript.value.trim()) return
  const intent = await voiceStore.sendTranscript({ transcript: transcript.value })
  // 若為改寫意圖且尚未填寫選區，預設用 transcript 作為待改寫文本
  if (intent.intent_type === 'rewrite_span' && !selectedText.value) {
    selectedText.value = transcript.value
    await runRewrite()
  }
}

const toggle = () => {
  voiceStore.toggleListening()
}

const runRewrite = async () => {
  if (!selectedText.value.trim()) return
  await rewriteStore.fetchSuggestions({
    source_text: selectedText.value,
    style_hint: styleHint.value || undefined,
  })
}

const apply = async (id: string) => {
  await rewriteStore.applySuggestion(id)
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
.controls {
  display: flex;
  gap: 8px;
}
input {
  flex: 1;
  padding: 8px;
  border-radius: 6px;
  border: 1px solid #374151;
  background: #111827;
  color: #e5e7eb;
}
button {
  padding: 8px 12px;
  border: none;
  border-radius: 6px;
  background: #2563eb;
  color: #fff;
  cursor: pointer;
}
.hint {
  color: #9ca3af;
  margin-top: 8px;
}
.error {
  color: #f87171;
}
.suggestions {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 12px;
  margin-top: 12px;
}
.sug {
  background: #111827;
  padding: 10px;
  border-radius: 8px;
}
.badge {
  display: inline-block;
  background: #7c3aed;
  color: #fff;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 12px;
  margin-bottom: 6px;
}
.secondary {
  margin-top: 8px;
  background: #10b981;
  border: none;
  padding: 6px 10px;
  border-radius: 6px;
  color: #fff;
  cursor: pointer;
}
</style>
