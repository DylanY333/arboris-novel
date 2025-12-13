import { defineStore } from 'pinia'
import { ref } from 'vue'

export interface PromptModule {
  id?: number
  module_id: string
  name: string
  category?: string | null
  sub_category?: string | null
  tags?: string[] | null
  prompt?: string | null
  version?: string | null
  source?: string | null
}

export const usePromptModuleStore = defineStore('prompt-modules', () => {
  const modules = ref<PromptModule[]>([])
  const loading = ref(false)
  const error = ref<string | null>(null)

  async function fetchModules() {
    loading.value = true
    error.value = null
    try {
      // 後端骨架占位，暫以空陣列填充
      modules.value = modules.value.length ? modules.value : []
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取模組失敗'
    } finally {
      loading.value = false
    }
    return modules.value
  }

  return { modules, loading, error, fetchModules }
})
