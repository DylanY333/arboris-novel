<template>
  <div class="page">
    <h2>高光庫</h2>
    <div class="controls">
      <input v-model.number="chapterId" type="number" placeholder="章節 ID" />
      <button :disabled="store.loading" @click="load">讀取</button>
      <button :disabled="store.loading" @click="extract">抽取並寫入</button>
      <span v-if="store.error" class="error">{{ store.error }}</span>
    </div>
    <div class="list">
      <div v-for="item in list" :key="item.id" class="card">
        <p class="badge">{{ item.type }}</p>
        <p>{{ item.text }}</p>
        <small>強度：{{ item.strength ?? '—' }}</small>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import { useHighlightsStore } from '@/stores/highlights'

const store = useHighlightsStore()
const chapterId = ref<number | null>(null)

const list = computed(() => {
  if (!chapterId.value) return []
  return store.highlightsByChapter[chapterId.value] || []
})

const load = async () => {
  if (!chapterId.value) return
  await store.fetchByChapter(chapterId.value)
}

const extract = async () => {
  if (!chapterId.value) return
  await store.extractForChapter(chapterId.value)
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
  width: 140px;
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
  background: #10b981;
  color: #fff;
  cursor: pointer;
}
.list {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 12px;
}
.card {
  background: #1f2937;
  padding: 12px;
  border-radius: 8px;
}
.badge {
  display: inline-block;
  background: #2563eb;
  color: white;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 12px;
  margin-bottom: 6px;
}
.error {
  color: #f87171;
}
</style>
