/**
 * 爬虫管理API
 * 需求: 爬虫管理模块
 */

import request from './request'

// ==================== 类型定义 ====================

export interface CrawlerTaskConfig {
  id: string
  name: string
  description?: string
  task_type: 'url' | 'keyword' | 'security'
  target_url?: string
  search_keywords?: string
  crawl_mode: 'single' | 'recursive'
  max_depth: number
  max_pages: number
  url_include_patterns: string[]
  url_exclude_patterns: string[]
  request_interval: number
  concurrent_requests: number
  include_external_links: boolean
  external_link_depth: number
  schedule?: string
  schedule_preset?: string
  status: string
  last_run_time?: string
  next_run_time?: string
  created_at: string
  updated_at: string
}

export interface CreateTaskRequest {
  name: string
  description?: string
  task_type?: 'url' | 'keyword' | 'security'
  target_url?: string
  search_keywords?: string
  crawl_mode?: 'single' | 'recursive'
  max_depth?: number
  max_pages?: number
  url_include_patterns?: string[]
  url_exclude_patterns?: string[]
  request_interval?: number
  concurrent_requests?: number
  include_external_links?: boolean
  external_link_depth?: number
  schedule?: string
  schedule_preset?: string
  run_immediately?: boolean
}

export interface UpdateTaskRequest {
  name?: string
  description?: string
  task_type?: 'url' | 'keyword' | 'security'
  target_url?: string
  search_keywords?: string
  crawl_mode?: 'single' | 'recursive'
  max_depth?: number
  max_pages?: number
  url_include_patterns?: string[]
  url_exclude_patterns?: string[]
  request_interval?: number
  concurrent_requests?: number
  schedule?: string
  schedule_preset?: string
}

export interface UpdateStatusRequest {
  status: 'active' | 'paused'
}

export interface TaskListResponse {
  tasks: CrawlerTaskConfig[]
  total: number
}

export interface GlobalConfig {
  default_crawl_mode: string
  default_max_depth: number
  default_max_pages: number
  default_request_interval: number
  default_concurrent_requests: number
  default_include_external_links: boolean
  default_external_link_depth: number
  default_url_exclude_patterns: string[]
}

export interface CrawlHistory {
  id: string
  task_id: string
  task_name?: string
  start_time: string
  end_time?: string
  status: string
  pages_crawled: number
  documents_created: number
  documents_updated: number
  errors_count: number
  duration_seconds?: number
}

export interface CrawlHistoryDetail extends CrawlHistory {
  crawled_urls: Array<{ url: string; title?: string; crawled_at: string }>
  error_logs: Array<{ url: string; error: string; time: string }>
  skipped_urls: Array<{ url: string; reason: string; time: string }>
  config_snapshot?: Record<string, any>
}

export interface HistoryListResponse {
  items: CrawlHistory[]
  total: number
  page: number
  page_size: number
}

export interface SuccessResponse {
  success: boolean
  message: string
}

// ==================== 任务管理API ====================

/**
 * 创建爬虫任务
 */
export const createTask = (data: CreateTaskRequest) => {
  return request.post<any, CrawlerTaskConfig>('/crawler-management/tasks', data)
}

/**
 * 获取任务列表
 */
export const getTasks = (params?: { status?: string; page?: number; page_size?: number }) => {
  return request.get<any, TaskListResponse>('/crawler-management/tasks', { params })
}

/**
 * 获取任务详情
 */
export const getTask = (taskId: string) => {
  return request.get<any, CrawlerTaskConfig>(`/crawler-management/tasks/${taskId}`)
}

/**
 * 更新任务
 */
export const updateTask = (taskId: string, data: UpdateTaskRequest) => {
  return request.put<any, CrawlerTaskConfig>(`/crawler-management/tasks/${taskId}`, data)
}

/**
 * 删除任务
 */
export const deleteTask = (taskId: string) => {
  return request.delete<any, SuccessResponse>(`/crawler-management/tasks/${taskId}`)
}

/**
 * 更新任务状态
 */
export const updateTaskStatus = (taskId: string, data: UpdateStatusRequest) => {
  return request.patch<any, CrawlerTaskConfig>(`/crawler-management/tasks/${taskId}/status`, data)
}

/**
 * 手动触发任务
 */
export const triggerTask = (taskId: string) => {
  return request.post<any, SuccessResponse>(`/crawler-management/tasks/${taskId}/trigger`)
}

/**
 * 停止任务
 */
export const stopTask = (taskId: string) => {
  return request.post<any, SuccessResponse>(`/crawler-management/tasks/${taskId}/stop`)
}

// ==================== 全局配置API ====================

/**
 * 获取全局配置
 */
export const getGlobalConfig = () => {
  return request.get<any, GlobalConfig>('/crawler-management/config')
}

/**
 * 更新全局配置
 */
export const updateGlobalConfig = (data: Partial<GlobalConfig>) => {
  return request.put<any, GlobalConfig>('/crawler-management/config', data)
}

// ==================== 历史记录API ====================

/**
 * 获取历史记录列表
 */
export const getHistory = (params?: {
  task_id?: string
  status?: string
  page?: number
  page_size?: number
}) => {
  return request.get<any, HistoryListResponse>('/crawler-management/history', { params })
}

/**
 * 获取历史记录详情
 */
export const getHistoryDetail = (historyId: string) => {
  return request.get<any, CrawlHistoryDetail>(`/crawler-management/history/${historyId}`)
}

// ==================== 预设周期选项 ====================

export const SCHEDULE_PRESETS = [
  { value: 'none', label: '不定时' },
  { value: 'hourly', label: '每小时' },
  { value: 'daily', label: '每天' },
  { value: 'weekly', label: '每周' },
  { value: 'monthly', label: '每月' },
  { value: 'custom', label: '自定义' }
]

export const CRAWL_MODES = [
  { value: 'single', label: '单页面' },
  { value: 'recursive', label: '递归爬取' }
]

export const TASK_STATUSES = [
  { value: '', label: '全部' },
  { value: 'active', label: '活跃' },
  { value: 'paused', label: '暂停' },
  { value: 'running', label: '运行中' },
  { value: 'failed', label: '失败' }
]

export const TASK_TYPES = [
  { value: 'url', label: 'URL检索', description: '爬取指定URL的网页内容' },
  { value: 'keyword', label: '全网检索', description: '通过搜索引擎检索关键词' },
  { value: 'security', label: '安全信息检索', description: '扫描目标站点的安全漏洞和风险' }
]
