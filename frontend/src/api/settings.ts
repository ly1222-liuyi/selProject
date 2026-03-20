import request from './request'

// LLM配置
export interface LLMSettings {
  provider: string
  enabled: boolean
  temperature: number
  max_tokens: number
  base_url: string
  api_key: string
  model: string
}

// 搜索引擎配置
export interface SearchSettings {
  provider: string
  enabled: boolean
  max_results: number
  language: string
  searxng_url: string
  tavily_key: string
  tavily_depth: string
}

// 向量检索配置
export interface VectorSettings {
  enabled: boolean
  provider: string  // xinference, siliconflow, openai
  xinference_url: string
  embedding_model: string
  rerank_model: string
  vector_top_k: number
  rerank_top_k: number
  api_key: string  // 硅基流动/OpenAI需要
  api_base_url: string  // API基础地址
}

// 视觉模型配置
export interface VisualSettings {
  enabled: boolean
  provider: string
  api_base_url: string
  api_key: string
  model_name: string
  timeout: number
}

// 测试连接响应
export interface TestConnectionResponse {
  success: boolean
  message: string
}

// LLM配置API
export const getLLMSettings = () => {
  return request.get<any, LLMSettings>('/settings/llm')
}

export const updateLLMSettings = (data: LLMSettings) => {
  return request.put<any, LLMSettings>('/settings/llm', data)
}

export const testLLMConnection = (data?: Partial<LLMSettings>) => {
  return request.post<any, TestConnectionResponse>('/settings/llm/test', data || {})
}

// 搜索引擎配置API
export const getSearchSettings = () => {
  return request.get<any, SearchSettings>('/settings/search')
}

export const updateSearchSettings = (data: SearchSettings) => {
  return request.put<any, SearchSettings>('/settings/search', data)
}

export const testSearchConnection = (data?: Partial<SearchSettings>) => {
  return request.post<any, TestConnectionResponse>('/settings/search/test', data || {})
}

// 向量检索配置API
export const getVectorSettings = () => {
  return request.get<any, VectorSettings>('/settings/vector')
}

export const updateVectorSettings = (data: VectorSettings) => {
  return request.put<any, VectorSettings>('/settings/vector', data)
}

export const testVectorConnection = (data?: Partial<VectorSettings>) => {
  return request.post<any, TestConnectionResponse>('/settings/vector/test', data || {})
}

// 视觉模型配置API
export const getVisualSettings = () => {
  return request.get<any, VisualSettings>('/settings/visual')
}

export const updateVisualSettings = (data: VisualSettings) => {
  return request.put<any, VisualSettings>('/settings/visual', data)
}

export const testVisualConnection = (data?: Partial<VisualSettings>) => {
  return request.post<any, TestConnectionResponse>('/settings/visual/test', data || {})
}
