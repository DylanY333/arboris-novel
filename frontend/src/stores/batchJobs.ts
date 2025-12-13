import { defineStore } from 'pinia'
import { ref } from 'vue'
import { batchJobAPI, type BatchJob, type BatchJobDetail, type BatchJobCreatePayload } from '@/api/batchJobs'

export const useBatchJobStore = defineStore('batchJobs', () => {
  const jobs = ref<BatchJob[]>([])
  const currentJob = ref<BatchJobDetail | null>(null)
  const loadingList = ref(false)
  const loadingJob = ref(false)
  const error = ref<string | null>(null)

  async function fetchJobs() {
    loadingList.value = true
    try {
      jobs.value = await batchJobAPI.list()
    } catch (err) {
      error.value = err instanceof Error ? err.message : '無法取得批次任務'
    } finally {
      loadingList.value = false
    }
  }

  async function fetchJob(jobId: number) {
    loadingJob.value = true
    try {
      currentJob.value = await batchJobAPI.detail(jobId)
    } catch (err) {
      error.value = err instanceof Error ? err.message : '無法取得批次任務內容'
    } finally {
      loadingJob.value = false
    }
  }

  async function createJob(payload: BatchJobCreatePayload) {
    const job = await batchJobAPI.create(payload)
    jobs.value = [job, ...jobs.value]
    return job
  }

  async function cancelJob(jobId: number) {
    const job = await batchJobAPI.cancel(jobId)
    jobs.value = jobs.value.map((existing) => (existing.id === jobId ? job : existing))
    if (currentJob.value?.id === jobId) {
      currentJob.value = { ...currentJob.value, status: job.status, finished_at: job.finished_at }
    }
  }

  async function addItem(jobId: number, file: File) {
    const detail = await batchJobAPI.addItem(jobId, file)
    if (currentJob.value?.id === jobId) {
      currentJob.value = detail
    }
    return detail
  }

  return {
    jobs,
    currentJob,
    loadingList,
    loadingJob,
    error,
    fetchJobs,
    fetchJob,
    createJob,
    cancelJob,
    addItem,
  }
})
