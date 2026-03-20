"""
文档解析API - 提供文件内容提取接口
"""
from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import logging

from app.services.document_parser import extract_text_from_file, extract_structured_from_file, estimate_tokens

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/document", tags=["document"])


class ParseResponse(BaseModel):
    """解析响应"""
    success: bool
    text: str
    filename: str
    char_count: int
    error: str = ""


class StructuredSegment(BaseModel):
    """结构化分段"""
    title: str = ""
    content: str
    type: str = "paragraph"  # section, paragraph, list, table
    char_count: int
    token_count: int = 0  # 估算的token数量


class StructuredParseResponse(BaseModel):
    """结构化解析响应"""
    success: bool
    filename: str
    segments: List[StructuredSegment]
    total_segments: int
    total_chars: int
    total_tokens: int = 0  # 估算的总token数
    error: str = ""


class SegmentRequest(BaseModel):
    """分段请求"""
    text: str
    segment_identifier: str = "\n\n"
    max_segment_length: int = 500
    overlap_length: int = 50
    remove_extra_spaces: bool = True
    remove_urls: bool = False


class SegmentResponse(BaseModel):
    """分段响应"""
    success: bool
    segments: List[str]
    total_segments: int
    average_length: int


@router.post("/parse", response_model=ParseResponse)
async def parse_document(file: UploadFile = File(...)):
    """
    解析上传的文档，提取文本内容
    
    支持的格式: PDF, DOCX, TXT, MD, HTML, CSV
    """
    try:
        # 读取文件内容
        content = await file.read()
        
        # 提取文本
        text = extract_text_from_file(content, file.filename or "unknown")
        
        return ParseResponse(
            success=True,
            text=text,
            filename=file.filename or "unknown",
            char_count=len(text)
        )
    except ValueError as e:
        return ParseResponse(
            success=False,
            text="",
            filename=file.filename or "unknown",
            char_count=0,
            error=str(e)
        )
    except Exception as e:
        logger.error(f"文档解析失败: {e}")
        return ParseResponse(
            success=False,
            text="",
            filename=file.filename or "unknown",
            char_count=0,
            error=f"解析失败: {str(e)}"
        )


@router.post("/parse-structured", response_model=StructuredParseResponse)
async def parse_document_structured(
    file: UploadFile = File(...),
    max_tokens: int = 500,
    overlap_tokens: int = 50
):
    """
    结构化解析文档，智能识别标题和段落
    
    支持的格式: PDF, DOCX, TXT, MD, HTML, CSV
    返回按语义分段的内容，每个分段包含标题和内容
    
    参数:
    - max_tokens: 每个分段的最大token数（默认500）
    - overlap_tokens: 分段重叠的token数（默认50）
    """
    try:
        content = await file.read()
        
        # 提取结构化内容，传入token限制
        segments = extract_structured_from_file(
            content, 
            file.filename or "unknown",
            max_tokens=max_tokens,
            overlap_tokens=overlap_tokens
        )
        
        # 转换为响应格式
        structured_segments = []
        total_tokens = 0
        for seg in segments:
            content_text = seg.get("content", "")
            token_count = estimate_tokens(content_text)
            total_tokens += token_count
            structured_segments.append(
                StructuredSegment(
                    title=seg.get("title", ""),
                    content=content_text,
                    type=seg.get("type", "paragraph"),
                    char_count=len(content_text),
                    token_count=token_count
                )
            )
        
        total_chars = sum(seg.char_count for seg in structured_segments)
        
        return StructuredParseResponse(
            success=True,
            filename=file.filename or "unknown",
            segments=structured_segments,
            total_segments=len(structured_segments),
            total_chars=total_chars,
            total_tokens=total_tokens
        )
    except ValueError as e:
        return StructuredParseResponse(
            success=False,
            filename=file.filename or "unknown",
            segments=[],
            total_segments=0,
            total_chars=0,
            total_tokens=0,
            error=str(e)
        )
    except Exception as e:
        logger.error(f"结构化解析失败: {e}")
        return StructuredParseResponse(
            success=False,
            filename=file.filename or "unknown",
            segments=[],
            total_segments=0,
            total_chars=0,
            total_tokens=0,
            error=f"解析失败: {str(e)}"
        )


@router.post("/segment", response_model=SegmentResponse)
async def segment_text(request: SegmentRequest):
    """
    对文本进行分段处理
    """
    try:
        text = request.text
        
        # 转换分段标识符
        identifier = request.segment_identifier
        if identifier == "\\n\\n":
            identifier = "\n\n"
        elif identifier == "\\n":
            identifier = "\n"
        
        # 先按分段标识符分割（保留原始换行符用于分割）
        segments = [s.strip() for s in text.split(identifier) if s.strip()]
        
        # 对每个分段应用预处理规则
        import re
        processed_segments = []
        for seg in segments:
            processed_seg = seg
            if request.remove_extra_spaces:
                # 只替换连续的空格和制表符，保留单个空格
                processed_seg = re.sub(r'[ \t]+', ' ', processed_seg)
                # 替换连续的换行为单个换行
                processed_seg = re.sub(r'\n{3,}', '\n\n', processed_seg)
            if request.remove_urls:
                processed_seg = re.sub(r'https?://[^\s]+', '', processed_seg)
                processed_seg = re.sub(r'[\w.-]+@[\w.-]+\.\w+', '', processed_seg)
            processed_seg = processed_seg.strip()
            if processed_seg:
                processed_segments.append(processed_seg)
        
        # 按最大长度进一步分割
        max_len = request.max_segment_length
        overlap = request.overlap_length
        final_segments = []
        
        for seg in processed_segments:
            if len(seg) <= max_len:
                final_segments.append(seg)
            else:
                # 需要进一步分割
                start = 0
                while start < len(seg):
                    end = min(start + max_len, len(seg))
                    final_segments.append(seg[start:end].strip())
                    start = end - overlap
                    if start >= len(seg) - overlap:
                        break
        
        # 过滤空分段
        final_segments = [s for s in final_segments if s.strip()]
        
        # 计算平均长度
        avg_len = sum(len(s) for s in final_segments) // len(final_segments) if final_segments else 0
        
        return SegmentResponse(
            success=True,
            segments=final_segments,  # 返回所有分段
            total_segments=len(final_segments),
            average_length=avg_len
        )
    except Exception as e:
        logger.error(f"分段处理失败: {e}")
        return SegmentResponse(
            success=False,
            segments=[],
            total_segments=0,
            average_length=0
        )
