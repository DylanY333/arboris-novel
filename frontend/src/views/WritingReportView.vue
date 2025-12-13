<template>
  <div class="page">
    <h2>寫作月報</h2>
    <div class="controls">
      <input v-model="month" type="text" placeholder="YYYY-MM（預設本月）" />
      <button :disabled="store.loading" @click="load">
        {{ store.loading ? '載入中...' : '取得月報' }}
      </button>
      <span v-if="store.error" class="error">{{ store.error }}</span>
    </div>
    <div v-if="store.currentReport" class="card">
      <p>月份：{{ store.currentReport.month }}</p>
      <p>改寫次數：{{ store.currentReport.summary?.rewrite_total ?? 0 }}</p>
      <p>追蹤天數：{{ store.currentReport.summary?.days_tracked ?? 0 }}</p>
      <h4>風格偏好</h4>
      <pre>{{ JSON.stringify(store.currentReport.summary?.style_breakdown || {}, null, 2) }}</pre>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useHabitsStore } from '@/stores/habits'

const store = useHabitsStore()
const month = ref('')

const load = async () => {
  await store.fetchMonthlyReport(month.value || undefined)
}
</script>

<style scoped>
.page {
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.controls {
  display: flex;
  gap: 8px;
  align-items: center;
}
input {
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
.card {
  background: #1f2937;
  padding: 12px;
  border-radius: 8px;
}
.error {
  color: #f87171;
}
</style>
