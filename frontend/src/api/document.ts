import request from '@/api/request'

export interface ParseResponse {
  success: boolean
  text: string
  filename: string
  char_count: number
  error?: string
}

export interface StructuredSegment {
  title: string
  content: string
  type: string  // section, paragraph, list, table
  char_count: number
  token_count: number
}

export interface StructuredParseResponse {
  success: boolean
  filename: string
  segments: StructuredSegment[]
  total_segments: number
  total_chars: number
  total_tokens: number
  error?: string
}

export interface SegmentRequest {
  text: string
  segment_identifier: string
  max_segment_length: number
  overlap_length: number
  remove_extra_spaces: boolean
  remove_urls: boolean
}

export interface SegmentResponse {
  success: boolean
  segments: string[]
  total_segments: number
  average_length: number
}

/**
 * 解析文档，提取文本内容
 */
export async function parseDocument(file: File): Promise<ParseResponse> {
  const formData = new FormData()
  formData.append('file', file)
  
  return request({
    url: '/document/parse',
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}

/**
 * 结构化解析文档，智能识别标题和段落
 * @param file 文件
 * @param maxTokens 每个分段的最大token数（默认500）
 * @param overlapTokens 分段重叠的token数（默认50）
 */
export async function parseDocumentStructured(
  file: File, 
  maxTokens: number = 500, 
  overlapTokens: number = 50
): Promise<StructuredParseResponse> {
  const formData = new FormData()
  formData.append('file', file)
  
  return request({
    url: `/document/parse-structured?max_tokens=${maxTokens}&overlap_tokens=${overlapTokens}`,
    method: 'post',
    data: formData,
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    timeout: 300000  // 5分钟超时，PDF解析可能需要较长时间
  })
}

/**
 * 对文本进行分段处理
 */
export async function segmentText(data: SegmentRequest): Promise<SegmentResponse> {
  return request({
    url: '/document/segment',
    method: 'post',
    data
  })
}
