<script setup lang="ts">
import { ref, watch } from 'vue'
import type { CharacterProfile } from '@/stores/characterProfiles'

const props = defineProps<{
  modelValue: CharacterProfile | null
  loading?: boolean
}>()

const emit = defineEmits<{
  (e: 'update:modelValue', value: CharacterProfile | null): void
  (e: 'save'): void
  (e: 'delete'): void
}>()

const localProfile = ref<CharacterProfile | null>(null)
const identityText = ref('')
const psychologyText = ref('')
const voiceText = ref('')
const tagsInput = ref('')
const jsonError = ref<string | null>(null)

const ensureProfile = () => {
  if (!localProfile.value) {
    localProfile.value = {
      name: '',
      project_id: '',
      novel_id: '',
      identity_core: null,
      psychology: null,
      voice: null,
      citaf: null,
      tags: [],
    }
  }
}

const syncFromProps = (value: CharacterProfile | null) => {
  localProfile.value = value ? { ...value } : null
  identityText.value = value?.identity_core ? JSON.stringify(value.identity_core, null, 2) : ''
  psychologyText.value = value?.psychology ? JSON.stringify(value.psychology, null, 2) : ''
  voiceText.value = value?.voice ? JSON.stringify(value.voice, null, 2) : ''
  tagsInput.value = value?.tags?.join(', ') ?? ''
  jsonError.value = null
}

watch(
  () => props.modelValue,
  value => syncFromProps(value),
  { immediate: true }
)

const emitUpdate = () => emit('update:modelValue', localProfile.value ? { ...localProfile.value } : null)

const updateField = (key: 'name' | 'project_id' | 'novel_id', val: string) => {
  ensureProfile()
  if (!localProfile.value) return
  localProfile.value[key] = val
  emitUpdate()
}

const updateTags = (val: string) => {
  tagsInput.value = val
  ensureProfile()
  if (!localProfile.value) return
  const tags = val
    .split(',')
    .map(tag => tag.trim())
    .filter(Boolean)
  localProfile.value.tags = tags.length ? tags : []
  emitUpdate()
}

const updateJsonField = (field: 'identity_core' | 'psychology' | 'voice', text: string) => {
  if (field === 'identity_core') identityText.value = text
  if (field === 'psychology') psychologyText.value = text
  if (field === 'voice') voiceText.value = text

  ensureProfile()
  if (!localProfile.value) return

  if (!text.trim()) {
    ;(localProfile.value as Record<string, unknown>)[field] = null
    jsonError.value = null
    emitUpdate()
    return
  }

  try {
    ;(localProfile.value as Record<string, unknown>)[field] = JSON.parse(text)
    jsonError.value = null
    emitUpdate()
  } catch (err) {
    jsonError.value = 'JSON 格式錯誤，請檢查內容'
  }
}

const onSave = () => {
  if (jsonError.value) return
  emit('save')
}

const onDelete = () => emit('delete')
</script>

<template>
  <div class="space-y-4">
    <div class="grid md:grid-cols-2 gap-4">
      <div class="space-y-1">
        <label class="text-sm font-medium text-slate-700">角色名稱 *</label>
        <input
          :value="localProfile?.name ?? ''"
          type="text"
          class="w-full rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
          placeholder="輸入角色名稱"
          @input="updateField('name', ($event.target as HTMLInputElement).value)"
        />
      </div>
      <div class="grid grid-cols-2 gap-3">
        <div class="space-y-1">
          <label class="text-sm font-medium text-slate-700">Project ID</label>
          <input
            :value="localProfile?.project_id ?? ''"
            type="text"
            class="w-full rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
            placeholder="可選，關聯 project_id"
            @input="updateField('project_id', ($event.target as HTMLInputElement).value)"
          />
        </div>
        <div class="space-y-1">
          <label class="text-sm font-medium text-slate-700">Novel ID</label>
          <input
            :value="localProfile?.novel_id ?? ''"
            type="text"
            class="w-full rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
            placeholder="可選，關聯 novel_id"
            @input="updateField('novel_id', ($event.target as HTMLInputElement).value)"
          />
        </div>
      </div>
    </div>

    <div class="space-y-1">
      <label class="text-sm font-medium text-slate-700">標籤（以逗號分隔）</label>
      <input
        :value="tagsInput"
        type="text"
        class="w-full rounded-xl border border-slate-200 px-4 py-2 focus:outline-none focus:ring-2 focus:ring-indigo-500"
        placeholder="例：主角、反派、配角"
        @input="updateTags(($event.target as HTMLInputElement).value)"
      />
    </div>

    <div class="grid md:grid-cols-3 gap-3">
      <div class="space-y-2">
        <div class="flex items-center justify-between">
          <label class="text-sm font-medium text-slate-700">身份核心 (identity_core)</label>
          <span class="text-xs text-slate-400">JSON</span>
        </div>
        <textarea
          :value="identityText"
          rows="6"
          class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 font-mono"
          placeholder='例如：{"name":"林安","role":"captain"}'
          @input="updateJsonField('identity_core', ($event.target as HTMLTextAreaElement).value)"
        ></textarea>
      </div>
      <div class="space-y-2">
        <div class="flex items-center justify-between">
          <label class="text-sm font-medium text-slate-700">心理 (psychology)</label>
          <span class="text-xs text-slate-400">JSON</span>
        </div>
        <textarea
          :value="psychologyText"
          rows="6"
          class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 font-mono"
          placeholder='例如：{"contradictions":["責任 vs 自由"]}'
          @input="updateJsonField('psychology', ($event.target as HTMLTextAreaElement).value)"
        ></textarea>
      </div>
      <div class="space-y-2">
        <div class="flex items-center justify-between">
          <label class="text-sm font-medium text-slate-700">聲音 (voice)</label>
          <span class="text-xs text-slate-400">JSON</span>
        </div>
        <textarea
          :value="voiceText"
          rows="6"
          class="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500 font-mono"
          placeholder='例如：{"tone":"calm","pacing":"slow"}'
          @input="updateJsonField('voice', ($event.target as HTMLTextAreaElement).value)"
        ></textarea>
      </div>
    </div>

    <p v-if="jsonError" class="text-sm text-rose-600">{{ jsonError }}</p>

    <div class="flex items-center gap-3">
      <button
        class="px-5 py-2 rounded-lg bg-indigo-600 text-white font-semibold text-sm hover:bg-indigo-700 transition disabled:opacity-60 disabled:cursor-not-allowed"
        :disabled="props.loading || !localProfile?.name?.trim() || !!jsonError"
        @click="onSave"
      >
        {{ props.loading ? '保存中…' : '保存角色' }}
      </button>
      <button
        v-if="localProfile?.id"
        class="px-4 py-2 rounded-lg border border-slate-200 text-slate-600 text-sm hover:bg-slate-50 transition"
        :disabled="props.loading"
        @click="onDelete"
      >
        刪除
      </button>
      <span v-if="!localProfile?.id" class="text-xs text-slate-500">新角色保存後才會生成 ID</span>
    </div>
  </div>
</template>
