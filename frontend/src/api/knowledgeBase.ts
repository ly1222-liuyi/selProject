import request from './request'

export interface KnowledgeBase {
  id: string
  name: string
  description: string | null
  color: string
  documentCount: number
  vectorCount: number
  
  // 分段设置
  segmentMode?: string
  segmentIdentifier?: string
  maxSegmentLength?: number
  overlapLength?: number
  parentChunkType?: string
  parentSegmentIdentifier?: string
  parentMaxLength?: number
  childSegmentIdentifier?: string
  childMaxLength?: number
  removeExtraSpaces?: boolean
  removeUrls?: boolean
  useQaSegment?: boolean
  qaLanguage?: string
  
  // 索引方式
  indexMode?: string
  embeddingModel?: string
  
  // 检索设置
  retrievalMode?: string
  enableRerank?: boolean
  rerankModel?: string
  topK?: number
  enableScoreThreshold?: boolean
  scoreThreshold?: number
  hybridMode?: string
  semanticWeight?: number
  
  createdAt: string
  updatedAt: string
}

export interface CreateKnowledgeBaseParams {
  name: string
  description?: string
  color?: string
  
  // 分段设置
  segment_mode?: string
  segment_identifier?: string
  max_segment_length?: number
  overlap_length?: number
  parent_chunk_type?: string
  parent_segment_identifier?: string
  parent_max_length?: number
  child_segment_identifier?: string
  child_max_length?: number
  remove_extra_spaces?: boolean
  remove_urls?: boolean
  use_qa_segment?: boolean
  qa_language?: string
  
  // 索引方式
  index_mode?: string
  embedding_model?: string
  
  // 检索设置
  retrieval_mode?: string
  enable_rerank?: boolean
  rerank_model?: string
  top_k?: number
  enable_score_threshold?: boolean
  score_threshold?: number
  hybrid_mode?: string
  semantic_weight?: number
}

export interface UpdateKnowledgeBaseParams {
  name?: string
  description?: string
  color?: string
  
  // 分段设置
  segment_mode?: string
  segment_identifier?: string
  max_segment_length?: number
  overlap_length?: number
  parent_chunk_type?: string
  parent_segment_identifier?: string
  parent_max_length?: number
  child_segment_identifier?: string
  child_max_length?: number
  remove_extra_spaces?: boolean
  remove_urls?: boolean
  use_qa_segment?: boolean
  qa_language?: string
  
  // 索引方式
  index_mode?: string
  embedding_model?: string
  
  // 检索设置
  retrieval_mode?: string
  enable_rerank?: boolean
  rerank_model?: string
  top_k?: number
  enable_score_threshold?: boolean
  score_threshold?: number
  hybrid_mode?: string
  semantic_weight?: number
}

// 获取所有知识库
export function getKnowledgeBases(): Promise<KnowledgeBase[]> {
  return request.get('/knowledge-bases')
}

// 创建知识库
export function createKnowledgeBase(data: CreateKnowledgeBaseParams): Promise<KnowledgeBase> {
  return request.post('/knowledge-bases', data)
}

// 获取单个知识库
export function getKnowledgeBase(id: string): Promise<KnowledgeBase> {
  return request.get(`/knowledge-bases/${id}`)
}

// 更新知识库
export function updateKnowledgeBase(id: string, data: UpdateKnowledgeBaseParams): Promise<KnowledgeBase> {
  return request.put(`/knowledge-bases/${id}`, data)
}

// 删除知识库
export function deleteKnowledgeBase(id: string): Promise<{ message: string }> {
  return request.delete(`/knowledge-bases/${id}`)
}

// 上传文档到知识库
export interface UploadDocumentResponse {
  success: boolean
  document_id: string
  filename: string
  segments_count: number
  message: string
}

export function uploadDocumentToKb(kbId: string, file: File): Promise<UploadDocumentResponse> {
  const formData = new FormData()
  formData.append('file', file)
  return request.post(`/knowledge-bases/${kbId}/documents`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}


// 下载文档
export function downloadDocument(kbId: string, docId: string): string {
  // 返回下载URL，让浏览器直接下载
  return `/api/knowledge-bases/${kbId}/documents/${docId}/download`
}

// 获取文档详情
export interface DocumentDetail {
  id: string
  title: string
  content: string
  source_url: string
  source_type: string
  source_department: string
  publish_date: string | null
  crawl_date: string | null
  knowledge_base_id: string
}

export function getDocumentDetail(kbId: string, docId: string): Promise<DocumentDetail> {
  return request.get(`/knowledge-bases/${kbId}/documents/${docId}`)
}

// 向量化相关接口
export interface VectorizeResponse {
  success: boolean
  total: number
  vectorized: number
  failed: number
  message: string
}

// 对知识库所有文档进行向量化
export function vectorizeKnowledgeBase(kbId: string): Promise<VectorizeResponse> {
  return request.post(`/knowledge-bases/${kbId}/vectorize`)
}

// 对单个文档进行向量化
export function vectorizeDocument(kbId: string, docId: string): Promise<{ success: boolean; message: string }> {
  return request.post(`/knowledge-bases/${kbId}/documents/${docId}/vectorize`)
}

// 获取向量化状态
export interface VectorizeStatusResponse {
  status: 'idle' | 'processing' | 'completed' | 'failed' | 'waiting' | 'parsing' | 'cleaning' | 'splitting' | 'indexing'
  total: number
  processed: number
  failed: number
  message: string
  // 新增字段 - 详细进度信息
  stage: string
  percentage: number
  task_id: string
}

export function getVectorizeStatus(kbId: string): Promise<VectorizeStatusResponse> {
  return request.get(`/knowledge-bases/${kbId}/vectorize/status`)
}

// 启动向量化任务
export interface StartVectorizeResponse {
  success: boolean
  message: string
  total?: number
  task_id?: string
}

export function startVectorize(kbId: string): Promise<StartVectorizeResponse> {
  return request.post(`/knowledge-bases/${kbId}/vectorize/start`)
}


// 重新排序知识库
export interface ReorderKnowledgeBasesParams {
  kb_ids: string[]
}

export function reorderKnowledgeBases(data: ReorderKnowledgeBasesParams): Promise<{ success: boolean; message: string }> {
  return request.put('/knowledge-bases/reorder', data)
}


// ============ 文档列表和管理 API ============

export interface DocumentItem {
  id: string
  title: string
  word_count: number
  source_type: string
  source_url: string
  publish_date?: string
  created_at: string
  status: string
}

export interface DocumentListParams {
  page?: number
  page_size?: number
  keyword?: string
}

export interface DocumentListResponse {
  items: DocumentItem[]
  total: number
  page: number
  page_size: number
}

// 获取文档列表
export function getDocuments(kbId: string, params: DocumentListParams = {}): Promise<DocumentListResponse> {
  return request.get(`/knowledge-bases/${kbId}/docs`, { params })
}

// 删除文档
export function deleteDocumentFromKb(kbId: string, docId: string): Promise<{ success: boolean; message: string }> {
  return request.delete(`/knowledge-bases/${kbId}/doc/${docId}`)
}

// 更新文档（标题、启用状态等）
export interface UpdateDocumentParams {
  title?: string
  enabled?: boolean
}

export interface UpdateDocumentResponse {
  success: boolean
  message: string
  document?: {
    id: string
    title: string
    status: string
  }
}

export function updateDocument(kbId: string, docId: string, data: UpdateDocumentParams): Promise<UpdateDocumentResponse> {
  return request.patch(`/knowledge-bases/${kbId}/doc/${docId}`, data)
}

// ============ 召回测试 API ============

export interface RecallTestParams {
  query: string
  retrieval_mode?: 'vector' | 'fulltext' | 'hybrid'
  top_k?: number
  score_threshold?: number
  enable_score_threshold?: boolean
  enable_rerank?: boolean
  rerank_model?: string
  hybrid_mode?: 'weight' | 'rerank'
  semantic_weight?: number
}

export interface RecallResult {
  content: string
  score: number
  document_id: string
  document_title: string
  hit_count?: number
  word_count?: number
  index_position?: number
}

export interface RecallTestResponse {
  results: RecallResult[]
  elapsed_ms: number
  total: number
  history_id?: string
}

// 召回测试
export function recallTest(kbId: string, params: RecallTestParams): Promise<RecallTestResponse> {
  return request.post(`/knowledge-bases/${kbId}/recall-test`, params)
}

// 召回测试历史记录
export interface RecallHistoryItem {
  id: string
  query_text: string
  retrieval_mode: string
  result_count: number
  created_at: string
}

export interface RecallHistoryListResponse {
  items: RecallHistoryItem[]
  total: number
}

// 获取召回测试历史记录
export function getRecallHistory(kbId: string, limit: number = 20): Promise<RecallHistoryListResponse> {
  return request.get(`/knowledge-bases/${kbId}/recall-history`, { params: { limit } })
}

// 获取召回测试历史记录详情
export interface RecallHistoryDetail {
  id: string
  query_text: string
  retrieval_mode: string
  top_k: number
  score_threshold: number
  result_count: number
  elapsed_ms: number
  results: RecallResult[]
  created_at: string
}

export function getRecallHistoryDetail(kbId: string, historyId: string): Promise<RecallHistoryDetail> {
  return request.get(`/knowledge-bases/${kbId}/recall-history/${historyId}`)
}
