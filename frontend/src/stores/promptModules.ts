import { defineStore } from 'pinia'
import { computed, ref } from 'vue'
import { PromptModulesAPI, type PromptModuleRead } from '@/api/promptModules'

export interface PromptModule extends PromptModuleRead {
  module_id: string
  name: string
  category?: string | null
  sub_category?: string | null
  tags?: string[] | null
  inputs?: Record<string, unknown> | null
  prompt?: string | null
  style?: string | null
  examples?: Array<Record<string, unknown>> | null
  version?: string | null
  lang?: string | null
  source?: string | null
}

export const usePromptModuleStore = defineStore('prompt-modules', () => {
  const modules = ref<PromptModule[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)
  const selectedModuleId = ref<string | null>(null)

  const selectedModule = computed(() => {
    if (!selectedModuleId.value) return null
    return modules.value.find(item => item.module_id === selectedModuleId.value) || null
  })

  const selectModule = (moduleId: string | null) => {
    selectedModuleId.value = moduleId
  }

  async function fetchModules(category?: string) {
    loading.value = true
    error.value = null
    try {
      modules.value = await PromptModulesAPI.list(category)
      if (modules.value.length && !selectedModule.value) {
        selectedModuleId.value = modules.value[0].module_id
      }
      if (!modules.value.length) {
        selectedModuleId.value = null
      }
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取模組失敗'
    } finally {
      loading.value = false
    }
    return modules.value
  }

  return {
    modules,
    loading,
    error,
    selectedModuleId,
    selectedModule,
    selectModule,
    fetchModules,
  }
})
