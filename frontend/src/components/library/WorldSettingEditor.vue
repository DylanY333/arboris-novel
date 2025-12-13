<template>
  <div class="space-y-3">
    <div>
      <label class="text-sm text-slate-600">名稱</label>
      <input v-model="draft.name" type="text" class="w-full border border-slate-200 rounded px-3 py-2 text-sm" />
    </div>
    <div>
      <label class="text-sm text-slate-600">描述</label>
      <textarea v-model="draft.description" rows="3" class="w-full border border-slate-200 rounded px-3 py-2 text-sm"></textarea>
    </div>
    <div>
      <label class="text-sm text-slate-600">核心規則</label>
      <textarea v-model="draft.core_rules" rows="2" class="w-full border border-slate-200 rounded px-3 py-2 text-sm"></textarea>
    </div>
    <div>
      <label class="text-sm text-slate-600">技術/魔法層級</label>
      <input v-model="draft.technology_level" type="text" class="w-full border border-slate-200 rounded px-3 py-2 text-sm" />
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
import type { GlobalWorldSettingPayload } from '@/api/resourceLibrary'

const props = defineProps<{
  modelValue: GlobalWorldSettingPayload
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', payload: GlobalWorldSettingPayload): void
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
