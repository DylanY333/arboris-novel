import { defineStore } from 'pinia'
import { ref } from 'vue'
import { DramaticAPI, type PlotGraphResponse, type RelationsResponse, type StorylineListResponse } from '@/api/dramatic'

export const useDramaticGraphStore = defineStore('dramaticGraph', () => {
  const loading = ref(false)
  const error = ref<string | null>(null)
  const relations = ref<RelationsResponse | null>(null)
  const plotGraph = ref<PlotGraphResponse | null>(null)
  const timeline = ref<RelationsResponse | null>(null)
  const storylines = ref<StorylineListResponse | null>(null)

  async function fetchRelations(projectId: string, chapterId?: number | null) {
    loading.value = true
    error.value = null
    try {
      relations.value = await DramaticAPI.getRelations(projectId, chapterId)
      return relations.value
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取關係圖失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchPlotGraph(projectId: string, chapterId?: number | null) {
    loading.value = true
    error.value = null
    try {
      plotGraph.value = await DramaticAPI.getPlotGraph(projectId, chapterId)
      return plotGraph.value
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取劇情圖失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchTimeline(projectId: string) {
    loading.value = true
    error.value = null
    try {
      timeline.value = await DramaticAPI.getRelationsTimeline(projectId)
      return timeline.value
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取時間線失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchStorylines(projectId: string) {
    loading.value = true
    error.value = null
    try {
      storylines.value = await DramaticAPI.getStorylines(projectId)
      return storylines.value
    } catch (err) {
      error.value = err instanceof Error ? err.message : '讀取故事線失敗'
      throw err
    } finally {
      loading.value = false
    }
  }

  return {
    loading,
    error,
    relations,
    plotGraph,
    timeline,
    storylines,
    fetchRelations,
    fetchPlotGraph,
    fetchTimeline,
    fetchStorylines,
  }
})
