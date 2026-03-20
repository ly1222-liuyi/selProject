import request from './request'

export interface CrawlerTask {
  task_id: string
  task_name: string
  status: string
  target_url: string
  last_run_time?: string
}

export interface TriggerCrawlRequest {
  max_pages?: number
}

export interface TriggerCrawlResponse {
  success: boolean
  message: string
  task_id: string
  celery_task_id: string
}

// 获取爬虫任务列表
export const getCrawlerTasks = (status?: string) => {
  return request.get<any, CrawlerTask[]>('/crawler/tasks', {
    params: { status }
  })
}

// 获取单个任务状态
export const getTaskStatus = (taskId: string) => {
  return request.get<any, CrawlerTask>(`/crawler/tasks/${taskId}/status`)
}

// 触发单个爬取任务
export const triggerCrawlTask = (taskId: string, data: TriggerCrawlRequest) => {
  return request.post<any, TriggerCrawlResponse>(
    `/crawler/tasks/${taskId}/trigger`,
    data
  )
}

// 触发所有活跃任务
export const triggerAllTasks = (data: TriggerCrawlRequest) => {
  return request.post('/crawler/tasks/trigger-all', data)
}
