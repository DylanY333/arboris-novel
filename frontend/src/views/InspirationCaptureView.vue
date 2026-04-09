<template>
  <div class="page">
    <div class="header-row">
      <div>
        <h2>靈感捕捉中心（進階入口）</h2>
        <p class="hint">這裡適合直接貼原始文本；若想走對話式引導，請返回靈感模式主入口。</p>
      </div>
      <button class="secondary" @click="goToInspirationMode">返回靈感模式主入口</button>
    </div>
    <div class="card">
      <label class="field">
        來源類型
        <select v-model="sourceType">
          <option value="wechat_video">微信視頻</option>
          <option value="douyin_video">抖音視頻</option>
          <option value="public_article">公眾號文章</option>
          <option value="other">其他</option>
        </select>
      </label>
      <label class="field">
        來源 URL（可選）
        <input v-model="sourceUrl" type="text" placeholder="https://..." />
      </label>
      <label class="field">
        標籤（逗號分隔，可選）
        <input v-model="tagsInput" type="text" placeholder="爽感,反轉,虐心" />
      </label>
      <label class="field">
        粘貼文本
        <textarea v-model="rawText" rows="8" placeholder="貼上文章或視頻字幕"></textarea>
      </label>
      <button :disabled="captureStore.loading" @click="handleCapture">
        {{ captureStore.loading ? '解析中...' : '解析靈感' }}
      </button>
      <p v-if="captureStore.error" class="error">{{ captureStore.error }}</p>
    </div>

    <div v-if="captureStore.currentCapture" class="grid">
      <div>
        <h3>高光節點</h3>
        <ul>
          <li v-for="(item, idx) in captureStore.currentCapture.highlights" :key="idx">
            <strong>{{ item.type }}</strong> · {{ item.text }}
          </li>
        </ul>
      </div>
      <div>
        <h3>情節模板</h3>
        <div v-for="(tpl, idx) in captureStore.currentCapture.templates" :key="idx" class="card">
          <h4>{{ tpl.title }}</h4>
          <p>{{ tpl.summary }}</p>
          <small>衝突：{{ tpl.conflict }}</small>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useCaptureStore } from '@/stores/capture'

const captureStore = useCaptureStore()

const router = useRouter()
const route = useRoute()

const sourceType = ref<'wechat_video' | 'douyin_video' | 'public_article' | 'other'>('other')
const sourceUrl = ref('')
const tagsInput = ref('')
const rawText = ref('')

const goToInspirationMode = () => {
  const queryProjectId = route.query.project_id
  const projectId = typeof queryProjectId === 'string' ? queryProjectId : undefined
  router.push({ name: 'InspirationMode', query: projectId ? { project_id: projectId } : undefined })
}

const handleCapture = async () => {
  if (!rawText.value.trim()) return
  await captureStore.captureFromSource({
    source_type: sourceType.value,
    source_url: sourceUrl.value || undefined,
    raw_text: rawText.value,
    tags: tagsInput.value
      ? tagsInput.value.split(',').map(t => t.trim()).filter(Boolean)
      : [],
  })
}
</script>

<style scoped>
.page {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 16px;
}
.card {
  background: #1f2937;
  padding: 16px;
  border-radius: 8px;
}
.header-row {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  align-items: center;
  justify-content: space-between;
}
.hint {
  margin-top: 6px;
  color: #9ca3af;
  font-size: 14px;
}
.secondary {
  padding: 8px 12px;
  border: 1px solid #374151;
  border-radius: 6px;
  background: #111827;
  color: #e5e7eb;
  cursor: pointer;
}
.secondary:hover {
  border-color: #6366f1;
  color: #c7d2fe;
}
.field {
  display: flex;
  flex-direction: column;
  gap: 4px;
  margin-bottom: 12px;
}
textarea,
input,
select {
  width: 100%;
  background: #111827;
  border: 1px solid #374151;
  color: #e5e7eb;
  border-radius: 4px;
  padding: 8px;
}
button {
  padding: 10px 16px;
  border: none;
  border-radius: 6px;
  background: linear-gradient(135deg, #2563eb, #7c3aed);
  color: #fff;
  cursor: pointer;
}
.error {
  color: #f87171;
}
.grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 16px;
}
</style>
