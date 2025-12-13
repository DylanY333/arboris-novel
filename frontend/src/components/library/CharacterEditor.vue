<template>
  <div class="space-y-3">
    <div>
      <label class="text-sm text-slate-600">名稱</label>
      <input v-model="draft.name" type="text" class="w-full border border-slate-200 rounded px-3 py-2 text-sm" />
    </div>
    <div>
      <label class="text-sm text-slate-600">身份定位</label>
      <input v-model="draft.identity" type="text" class="w-full border border-slate-200 rounded px-3 py-2 text-sm" />
    </div>
    <div>
      <label class="text-sm text-slate-600">性格/描述</label>
      <textarea v-model="draft.personality" rows="3" class="w-full border border-slate-200 rounded px-3 py-2 text-sm"></textarea>
    </div>
    <div>
      <label class="text-sm text-slate-600">目標 / 能力</label>
      <textarea v-model="draft.goals" rows="2" class="w-full border border-slate-200 rounded px-3 py-2 text-sm"></textarea>
    </div>
    <div>
      <label class="text-sm text-slate-600">標籤（以逗號分隔）</label>
      <input v-model="tagInput" type="text" class="w-full border border-slate-200 rounded px-3 py-2 text-sm" />
    </div>
    <label class="flex items-center gap-2 text-sm text-slate-600">
      <input type="checkbox" v-model="draft.is_public" />
      公開到資源市場
    </label>
  </div>
</template>

<script setup lang="ts">
import { computed, reactive, watch } from 'vue'
import type { GlobalCharacterPayload } from '@/api/resourceLibrary'

const props = defineProps<{
  modelValue: GlobalCharacterPayload
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', payload: GlobalCharacterPayload): void
}>()

const draft = reactive({ ...props.modelValue })

const tagInput = computed({
  get: () => (draft.tags || []).join(','),
  set: (value: string) => {
    draft.tags = value.split(',').map((tag) => tag.trim()).filter(Boolean)
  },
})

watch(
  () => draft,
  () => emit('update:modelValue', { ...draft }),
  { deep: true }
)
</script>
