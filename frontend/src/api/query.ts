import request from './request'

export interface QueryRequest {
  query: string
  user_id?: string
  source_types?: string[]
}

export interface CrawlUrlRequest {
  url: string
  max_depth?: number
  max_pages?: number
  auto_search?: boolean
  search_query?: string
}

export interface CrawlUrlResponse {
  success: boolean
  message: string
  pages_crawled: number
  documents_created: number
  documents_updated: number
  documents_skipped: number
  errors: string[]
  search_results?: QueryResponse
  task_id?: string
  stopped?: boolean
}

export interface CrawlStatusResponse {
  task_id: string
  status: 'pending' | 'running' | 'completed' | 'stopped' | 'failed'
  url?: string
  pages_crawled: number
  documents_created: number
  documents_updated: number
  documents_skipped: number
  errors: string[]
  stopped: boolean
  error_message?: string
  current_url?: string
}

export interface LinkInfo {
  url: string
  title: string
  publish_date?: string
}

export interface PreviewPageInfo {
  url: string
  title: string
  content_preview: string
  content_length: number
  links_count: number
}

export interface CrawlPreviewResponse {
  success: boolean
  message: string
  main_page: PreviewPageInfo
  discovered_links: LinkInfo[]
  estimated_pages: number
  error?: string
}

export interface QueryResponse {
  content: string
  sources: Array<{
    type: string
    title: string
    url: string
    snippet: string
    relevance: number
  }>
  confidence: number
  retrieval_method: string
  query: string
  timestamp: string
  sourceType?: string
}

export interface SearchRequest {
  query: string
  top_k?: number
  use_vector?: boolean
  use_rerank?: boolean
  filter_expired?: boolean
}

export interface SearchResult {
  title: string
  url: string
  snippet: string
  score: number
  department?: string
  publish_date?: string
  reranked?: boolean
}

export interface SearchResponse {
  query: string
  results: SearchResult[]
  total: number
  use_vector: boolean
  use_rerank: boolean
}

export interface DocumentListItem {
  id: string
  title: string
  source_url: string
  source_type: string
  source_department?: string
  publish_date?: string
  crawl_date: string
  status: string
}

export interface DocumentListResponse {
  documents: DocumentListItem[]
  total: number
}

// 智能问答
export const answerQuery = (data: QueryRequest) => {
  // 查询可能需要较长时间（特别是网络搜索），设置2分钟超时
  return request.post<any, QueryResponse>('/query/answer', data, {
    timeout: 120000 // 2分钟
  })
}

// URL即时爬取
export const crawlUrl = (data: CrawlUrlRequest) => {
  // 爬虫操作可能需要较长时间，设置5分钟超时
  return request.post<any, CrawlUrlResponse>('/query/crawl-url', data, {
    timeout: 300000 // 5分钟
  })
}

// URL预览（新增）
export const previewUrl = (params: { url: string; max_depth?: number }) => {
  return request.post<any, CrawlPreviewResponse>('/query/preview-url', null, {
    params,
    timeout: 60000 // 1分钟
  })
}

// 停止爬虫
export const stopCrawl = (taskId: string) => {
  return request.post<any, { success: boolean; message: string }>('/query/stop-crawl', null, {
    params: { task_id: taskId }
  })
}

// 获取爬虫任务状态
export const getCrawlStatus = (taskId: string) => {
  return request.get<any, CrawlStatusResponse>('/query/crawl-status', {
    params: { task_id: taskId }
  })
}

// 文档检索
export const searchDocuments = (data: SearchRequest) => {
  return request.post<any, SearchResponse>('/retrieval/search', data)
}

// 查询分析
export const analyzeQuery = (query: string) => {
  return request.get('/retrieval/analyze', { params: { query } })
}

// 批量索引
export const batchIndex = (limit: number = 100) => {
  return request.post('/retrieval/batch-index', null, { params: { limit } })
}

// 单文档索引
export const indexDocument = (documentId: string) => {
  return request.post(`/retrieval/index-document/${documentId}`)
}

// 获取文档列表
export const getDocuments = (params?: {
  status?: string
  source_type?: string
  department?: string
  knowledge_base_id?: string
  limit?: number
}) => {
  return request.get<any, DocumentListResponse>('/retrieval/documents', { params })
}

// 搜索设置接口（从settings模块导入）
export interface SearchSettings {
  provider: string
  enabled: boolean
  max_results: number
  language: string
  searxng_url: string
  tavily_key: string
  tavily_depth: string
}

// 获取搜索设置
export const getSearchSettings = () => {
  return request.get<any, SearchSettings>('/settings/search')
}

// 关键词搜索结果项
export interface KeywordSearchResultItem {
  title: string
  url: string
  snippet: string
  score: number
  domain?: string
}

// 关键词搜索响应
export interface KeywordSearchResponse {
  success: boolean
  query: string
  results: KeywordSearchResultItem[]
  total: number
  provider: string
  message?: string
}

// 关键词搜索请求
export interface KeywordSearchRequest {
  query: string
  max_results?: number
  language?: string
}

// 关键词搜索（直接调用搜索引擎，不查询知识库）
export const keywordSearch = (data: KeywordSearchRequest) => {
  return request.post<any, KeywordSearchResponse>('/query/keyword-search', data, {
    timeout: 60000 // 1分钟
  })
}

// ============================================================================
// 安全信息检索 API
// ============================================================================

// 安全问题项
export interface SecurityIssueItem {
  issue_type: string
  severity: 'critical' | 'high' | 'medium' | 'low' | 'info'
  title: string
  description: string
  url: string
  evidence?: string
  recommendation?: string
  detected_at: string
}

// 外链项
export interface ExternalLinkItem {
  url: string
  domain: string
  found_on: string
  suspicious: boolean
  reason?: string
}

// 安全扫描请求
export interface SecurityScanRequest {
  domain: string
  max_pages?: number
  check_external_links?: boolean
  check_sensitive_info?: boolean
  check_illegal_content?: boolean
  check_errors?: boolean
  include_subdomains?: boolean
  enhanced_mode?: boolean
}

// 安全扫描结果详情（包含在最终状态中）
export interface SecurityScanResultData {
  target_domain: string
  scan_start: string
  scan_end?: string
  pages_scanned: number
  issues: SecurityIssueItem[]
  issues_summary: {
    critical: number
    high: number
    medium: number
    low: number
    info: number
  }
  external_links: ExternalLinkItem[]
  search_results: any[]
  status: string
  error?: string
}

// 安全扫描初始响应
export interface SecurityScanResponse {
  success: boolean
  message: string
  task_id: string
  status: string
}

// 安全扫描状态响应
export interface SecurityScanStatusResponse {
  task_id: string
  status: 'pending' | 'running' | 'completed' | 'failed' | 'stopped'
  target_domain: string
  pages_scanned: number
  issues_count: number
  external_links_count: number
  current_url?: string
  scan_start?: string
  scan_end?: string
  result?: SecurityScanResultData
  error?: string
  latest_issues?: any[]
  latest_external_links?: any[]
  scanned_pages_list?: string[]
}

// 安全扫描（启动任务）
export const securityScan = (data: SecurityScanRequest) => {
  return request.post<any, SecurityScanResponse>('/query/security-scan', data)
}

// 停止安全扫描
export const stopSecurityScan = (taskId: string) => {
  return request.post<any, { success: boolean; message: string }>('/query/security-scan/stop', null, {
    params: { task_id: taskId }
  })
}

// 获取安全扫描状态
export const getSecurityScanStatus = (taskId: string) => {
  return request.get<any, SecurityScanStatusResponse>('/query/security-scan/status', {
    params: { task_id: taskId }
  })
}

// ============================================================================
// 搜索结果保存 API
// ============================================================================

// 保存搜索结果请求
export interface SaveSearchResultRequest {
  title: string
  url: string
  snippet: string
  domain?: string
}

// 保存搜索结果响应
export interface SaveSearchResultResponse {
  success: boolean
  message: string
  document_id?: string
  already_exists: boolean
}

// 批量保存搜索结果响应
export interface BatchSaveSearchResultsResponse {
  success: boolean
  total: number
  saved: number
  skipped: number
  failed: number
  errors: string[]
  document_ids: string[]
}

// 检查URL是否存在响应
export interface CheckUrlsExistResponse {
  exists: Record<string, boolean>
  document_ids: Record<string, string | null>
}

// 保存单个搜索结果到知识库
export const saveSearchResult = (data: SaveSearchResultRequest) => {
  return request.post<any, SaveSearchResultResponse>('/query/save-search-result', data)
}

// 批量保存搜索结果到知识库
export const batchSaveSearchResults = (results: SaveSearchResultRequest[]) => {
  return request.post<any, BatchSaveSearchResultsResponse>('/query/batch-save-search-results', { results })
}

// 检查URL列表是否已存在于知识库
export const checkUrlsExist = (urls: string[]) => {
  return request.get<any, CheckUrlsExistResponse>('/query/check-urls-exist', {
    params: { urls: urls.join(',') }
  })
}
