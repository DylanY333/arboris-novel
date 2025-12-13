import { defineStore } from 'pinia'
import { ref } from 'vue'
import { materialAPI, type Material, type MaterialCategory, type MaterialPayload, type MaterialQuery } from '@/api/material'

export const useMaterialStore = defineStore('materials', () => {
  const categories = ref<MaterialCategory[]>([])
  const materials = ref<Material[]>([])
  const loadingCategories = ref(false)
  const loadingMaterials = ref(false)
  const error = ref<string | null>(null)

  async function fetchCategories() {
    loadingCategories.value = true
    try {
      categories.value = await materialAPI.listCategories()
    } catch (err) {
      error.value = err instanceof Error ? err.message : '取得素材分類失敗'
    } finally {
      loadingCategories.value = false
    }
  }

  async function fetchMaterials(query: MaterialQuery = {}) {
    loadingMaterials.value = true
    try {
      materials.value = await materialAPI.listMaterials(query)
    } catch (err) {
      error.value = err instanceof Error ? err.message : '取得素材列表失敗'
    } finally {
      loadingMaterials.value = false
    }
  }

  async function createMaterial(payload: MaterialPayload) {
    const created = await materialAPI.createMaterial(payload)
    materials.value = [created, ...materials.value]
    return created
  }

  async function uploadMaterial(formData: FormData) {
    const created = await materialAPI.uploadMaterial(formData)
    materials.value = [created, ...materials.value]
    return created
  }

  async function publishMaterial(materialId: number, isPublic: boolean) {
    const updated = await materialAPI.publishMaterial(materialId, isPublic)
    materials.value = materials.value.map((item) => (item.id === materialId ? updated : item))
    return updated
  }

  async function deleteMaterial(materialId: number) {
    await materialAPI.deleteMaterial(materialId)
    materials.value = materials.value.filter((item) => item.id !== materialId)
  }

  async function refreshMaterial(materialId: number) {
    const updated = await materialAPI.getMaterial(materialId)
    const idx = materials.value.findIndex((item) => item.id === materialId)
    if (idx >= 0) {
      materials.value[idx] = updated
    } else {
      materials.value.unshift(updated)
    }
    return updated
  }

  async function createCategory(payload: Partial<MaterialCategory>) {
    const created = await materialAPI.createCategory(payload)
    categories.value = [...categories.value, created]
    return created
  }

  return {
    categories,
    materials,
    loadingCategories,
    loadingMaterials,
    error,
    fetchCategories,
    fetchMaterials,
    createMaterial,
    uploadMaterial,
    publishMaterial,
    deleteMaterial,
    refreshMaterial,
    createCategory,
  }
})
