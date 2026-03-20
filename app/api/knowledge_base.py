"""
知识库管理API
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, Field
from datetime import datetime
import json
import io

from app.database import get_db
from app.models.knowledge_base import KnowledgeBase


router = APIRouter(prefix="/api/knowledge-bases", tags=["knowledge-bases"])


class SegmentSettings(BaseModel):
    """分段设置"""
    segment_mode: str = Field(default='general', description="分段模式: general, parent-child")
    segment_identifier: str = Field(default='\\n\\n', description="分段标识符")
    max_segment_length: int = Field(default=500, description="分段最大长度(tokens)")
    overlap_length: int = Field(default=50, description="分段重叠长度(tokens)")
    
    # 父子分段设置
    parent_chunk_type: Optional[str] = Field(default='paragraph', description="父块类型: paragraph, fulltext")
    parent_segment_identifier: Optional[str] = Field(default='\\n\\n')
    parent_max_length: Optional[int] = Field(default=500)
    child_segment_identifier: Optional[str] = Field(default='\\n')
    child_max_length: Optional[int] = Field(default=200)
    
    # 文本预处理
    remove_extra_spaces: bool = Field(default=True)
    remove_urls: bool = Field(default=True)
    use_qa_segment: bool = Field(default=False)
    qa_language: Optional[str] = Field(default='Chinese')


class RetrievalSettings(BaseModel):
    """检索设置"""
    retrieval_mode: str = Field(default='vector', description="检索模式: vector, fulltext, hybrid")
    enable_rerank: bool = Field(default=True)
    rerank_model: Optional[str] = None
    top_k: int = Field(default=3, ge=1, le=20)
    enable_score_threshold: bool = Field(default=False)
    score_threshold: float = Field(default=0.5, ge=0, le=1)
    hybrid_mode: Optional[str] = Field(default='rerank')
    semantic_weight: Optional[float] = Field(default=0.7, ge=0, le=1)


class KnowledgeBaseCreate(BaseModel):
    """创建知识库请求"""
    name: str = Field(..., min_length=1, max_length=200, description="知识库名称")
    description: Optional[str] = Field(None, description="知识库描述")
    color: str = Field(default='#4285f4', description="知识库颜色")
    
    # 分段设置
    segment_mode: str = Field(default='general')
    segment_identifier: str = Field(default='\\n\\n')
    max_segment_length: int = Field(default=500)
    overlap_length: int = Field(default=50)
    parent_chunk_type: Optional[str] = Field(default='paragraph')
    parent_segment_identifier: Optional[str] = Field(default='\\n\\n')
    parent_max_length: Optional[int] = Field(default=500)
    child_segment_identifier: Optional[str] = Field(default='\\n')
    child_max_length: Optional[int] = Field(default=200)
    remove_extra_spaces: bool = Field(default=True)
    remove_urls: bool = Field(default=True)
    use_qa_segment: bool = Field(default=False)
    qa_language: Optional[str] = Field(default='Chinese')
    
    # 索引方式
    index_mode: str = Field(default='quality')
    embedding_model: Optional[str] = None
    
    # 检索设置
    retrieval_mode: str = Field(default='vector')
    enable_rerank: bool = Field(default=True)
    rerank_model: Optional[str] = None
    top_k: int = Field(default=3)
    enable_score_threshold: bool = Field(default=False)
    score_threshold: float = Field(default=0.5)
    hybrid_mode: Optional[str] = Field(default='rerank')
    semantic_weight: Optional[float] = Field(default=0.7)


class KnowledgeBaseUpdate(BaseModel):
    """更新知识库请求"""
    name: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    color: Optional[str] = None
    
    # 分段设置
    segment_mode: Optional[str] = None
    segment_identifier: Optional[str] = None
    max_segment_length: Optional[int] = None
    overlap_length: Optional[int] = None
    parent_chunk_type: Optional[str] = None
    parent_segment_identifier: Optional[str] = None
    parent_max_length: Optional[int] = None
    child_segment_identifier: Optional[str] = None
    child_max_length: Optional[int] = None
    remove_extra_spaces: Optional[bool] = None
    remove_urls: Optional[bool] = None
    use_qa_segment: Optional[bool] = None
    qa_language: Optional[str] = None
    
    # 索引方式
    index_mode: Optional[str] = None
    embedding_model: Optional[str] = None
    
    # 检索设置
    retrieval_mode: Optional[str] = None
    enable_rerank: Optional[bool] = None
    rerank_model: Optional[str] = None
    top_k: Optional[int] = None
    enable_score_threshold: Optional[bool] = None
    score_threshold: Optional[float] = None
    hybrid_mode: Optional[str] = None
    semantic_weight: Optional[float] = None


class KnowledgeBaseResponse(BaseModel):
    """知识库响应"""
    id: str
    name: str
    description: Optional[str]
    color: str
    documentCount: int
    vectorCount: int
    
    # 分段设置
    segmentMode: str = 'general'
    segmentIdentifier: str = '\\n\\n'
    maxSegmentLength: int = 500
    overlapLength: int = 50
    parentChunkType: Optional[str] = 'paragraph'
    parentSegmentIdentifier: Optional[str] = '\\n\\n'
    parentMaxLength: Optional[int] = 500
    childSegmentIdentifier: Optional[str] = '\\n'
    childMaxLength: Optional[int] = 200
    removeExtraSpaces: bool = True
    removeUrls: bool = True
    useQaSegment: bool = False
    qaLanguage: Optional[str] = 'Chinese'
    
    # 索引方式
    indexMode: str = 'quality'
    embeddingModel: Optional[str] = None
    
    # 检索设置
    retrievalMode: str = 'vector'
    enableRerank: bool = True
    rerankModel: Optional[str] = None
    topK: int = 3
    enableScoreThreshold: bool = False
    scoreThreshold: float = 0.5
    hybridMode: Optional[str] = 'rerank'
    semanticWeight: Optional[float] = 0.7
    
    createdAt: str
    updatedAt: str

    class Config:
        from_attributes = True


def _get_vector_config(db: Session) -> dict:
    """
    获取向量化配置
    从 SystemConfig 表中读取 category='vector' 的所有配置项
    
    Returns:
        dict: 配置字典，包含 enabled, xinference_url, embedding_model 等
    """
    from app.models.system_config import SystemConfig
    
    vector_configs = db.query(SystemConfig).filter(
        SystemConfig.category == 'vector'
    ).all()
    
    config_data = {}
    for item in vector_configs:
        config_data[item.key] = item.value
    
    return config_data


def kb_to_response(kb: KnowledgeBase) -> KnowledgeBaseResponse:
    """将数据库模型转换为响应模型"""
    return KnowledgeBaseResponse(
        id=kb.id,
        name=kb.name,
        description=kb.description,
        color=kb.color,
        documentCount=kb.document_count,
        vectorCount=kb.vector_count,
        segmentMode=kb.segment_mode or 'general',
        segmentIdentifier=kb.segment_identifier or '\\n\\n',
        maxSegmentLength=kb.max_segment_length or 500,
        overlapLength=kb.overlap_length or 50,
        parentChunkType=kb.parent_chunk_type,
        parentSegmentIdentifier=kb.parent_segment_identifier,
        parentMaxLength=kb.parent_max_length,
        childSegmentIdentifier=kb.child_segment_identifier,
        childMaxLength=kb.child_max_length,
        removeExtraSpaces=kb.remove_extra_spaces if kb.remove_extra_spaces is not None else True,
        removeUrls=kb.remove_urls if kb.remove_urls is not None else True,
        useQaSegment=kb.use_qa_segment or False,
        qaLanguage=kb.qa_language,
        indexMode=kb.index_mode or 'quality',
        embeddingModel=kb.embedding_model,
        retrievalMode=kb.retrieval_mode or 'vector',
        enableRerank=kb.enable_rerank if kb.enable_rerank is not None else True,
        rerankModel=kb.rerank_model,
        topK=kb.top_k or 3,
        enableScoreThreshold=kb.enable_score_threshold or False,
        scoreThreshold=kb.score_threshold or 0.5,
        hybridMode=kb.hybrid_mode,
        semanticWeight=kb.semantic_weight,
        createdAt=kb.created_at.isoformat() if kb.created_at else '',
        updatedAt=kb.updated_at.isoformat() if kb.updated_at else ''
    )


@router.get("", response_model=List[KnowledgeBaseResponse])
def list_knowledge_bases(db: Session = Depends(get_db)):
    """获取所有知识库列表"""
    try:
        kbs = db.query(KnowledgeBase).order_by(KnowledgeBase.sort_order.asc(), KnowledgeBase.created_at.asc()).all()
        
        # 如果没有知识库，创建默认知识库
        if not kbs:
            default_kb = KnowledgeBase(
                id='default',
                name='默认知识库',
                description='系统默认知识库，存储所有爬取的文档',
                color='#4285f4'
            )
            db.add(default_kb)
            db.commit()
            db.refresh(default_kb)
            kbs = [default_kb]
        
        # 更新每个知识库的文档数量
        from app.models.policy_document import PolicyDocument
        for kb in kbs:
            count = db.query(PolicyDocument).filter(
                PolicyDocument.knowledge_base_id == kb.id
            ).count()
            if kb.document_count != count:
                kb.document_count = count
                db.commit()
        
        return [kb_to_response(kb) for kb in kbs]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取知识库列表失败: {str(e)}")


@router.post("", response_model=KnowledgeBaseResponse)
def create_knowledge_base(data: KnowledgeBaseCreate, db: Session = Depends(get_db)):
    """创建新知识库"""
    try:
        # 生成唯一ID
        kb_id = str(int(datetime.now().timestamp() * 1000))
        
        kb = KnowledgeBase(
            id=kb_id,
            name=data.name,
            description=data.description,
            color=data.color,
            # 分段设置
            segment_mode=data.segment_mode,
            segment_identifier=data.segment_identifier,
            max_segment_length=data.max_segment_length,
            overlap_length=data.overlap_length,
            parent_chunk_type=data.parent_chunk_type,
            parent_segment_identifier=data.parent_segment_identifier,
            parent_max_length=data.parent_max_length,
            child_segment_identifier=data.child_segment_identifier,
            child_max_length=data.child_max_length,
            remove_extra_spaces=data.remove_extra_spaces,
            remove_urls=data.remove_urls,
            use_qa_segment=data.use_qa_segment,
            qa_language=data.qa_language,
            # 索引方式
            index_mode=data.index_mode,
            embedding_model=data.embedding_model,
            # 检索设置
            retrieval_mode=data.retrieval_mode,
            enable_rerank=data.enable_rerank,
            rerank_model=data.rerank_model,
            top_k=data.top_k,
            enable_score_threshold=data.enable_score_threshold,
            score_threshold=data.score_threshold,
            hybrid_mode=data.hybrid_mode,
            semantic_weight=data.semantic_weight
        )
        db.add(kb)
        db.commit()
        db.refresh(kb)
        
        return kb_to_response(kb)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"创建知识库失败: {str(e)}")


# ============ 知识库排序 API (必须在 /{kb_id} 路由之前) ============

class ReorderRequest(BaseModel):
    """重新排序请求"""
    kb_ids: List[str] = Field(..., description="按新顺序排列的知识库ID列表")


@router.put("/reorder")
def reorder_knowledge_bases(data: ReorderRequest, db: Session = Depends(get_db)):
    """
    重新排序知识库
    
    接收按新顺序排列的知识库ID列表，更新每个知识库的 sort_order
    """
    try:
        for index, kb_id in enumerate(data.kb_ids):
            kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
            if kb:
                kb.sort_order = index
        
        db.commit()
        return {"success": True, "message": "排序更新成功"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新排序失败: {str(e)}")


@router.get("/{kb_id}", response_model=KnowledgeBaseResponse)
def get_knowledge_base(kb_id: str, db: Session = Depends(get_db)):
    """获取单个知识库详情"""
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    return kb_to_response(kb)


@router.put("/{kb_id}", response_model=KnowledgeBaseResponse)
def update_knowledge_base(kb_id: str, data: KnowledgeBaseUpdate, db: Session = Depends(get_db)):
    """更新知识库"""
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    try:
        # 基本信息
        if data.name is not None:
            kb.name = data.name
        if data.description is not None:
            kb.description = data.description
        if data.color is not None:
            kb.color = data.color
        
        # 分段设置
        if data.segment_mode is not None:
            kb.segment_mode = data.segment_mode
        if data.segment_identifier is not None:
            kb.segment_identifier = data.segment_identifier
        if data.max_segment_length is not None:
            kb.max_segment_length = data.max_segment_length
        if data.overlap_length is not None:
            kb.overlap_length = data.overlap_length
        if data.parent_chunk_type is not None:
            kb.parent_chunk_type = data.parent_chunk_type
        if data.parent_segment_identifier is not None:
            kb.parent_segment_identifier = data.parent_segment_identifier
        if data.parent_max_length is not None:
            kb.parent_max_length = data.parent_max_length
        if data.child_segment_identifier is not None:
            kb.child_segment_identifier = data.child_segment_identifier
        if data.child_max_length is not None:
            kb.child_max_length = data.child_max_length
        if data.remove_extra_spaces is not None:
            kb.remove_extra_spaces = data.remove_extra_spaces
        if data.remove_urls is not None:
            kb.remove_urls = data.remove_urls
        if data.use_qa_segment is not None:
            kb.use_qa_segment = data.use_qa_segment
        if data.qa_language is not None:
            kb.qa_language = data.qa_language
        
        # 索引方式
        if data.index_mode is not None:
            kb.index_mode = data.index_mode
        if data.embedding_model is not None:
            kb.embedding_model = data.embedding_model
        
        # 检索设置
        if data.retrieval_mode is not None:
            kb.retrieval_mode = data.retrieval_mode
        if data.enable_rerank is not None:
            kb.enable_rerank = data.enable_rerank
        if data.rerank_model is not None:
            kb.rerank_model = data.rerank_model
        if data.top_k is not None:
            kb.top_k = data.top_k
        if data.enable_score_threshold is not None:
            kb.enable_score_threshold = data.enable_score_threshold
        if data.score_threshold is not None:
            kb.score_threshold = data.score_threshold
        if data.hybrid_mode is not None:
            kb.hybrid_mode = data.hybrid_mode
        if data.semantic_weight is not None:
            kb.semantic_weight = data.semantic_weight
        
        db.commit()
        db.refresh(kb)
        
        return kb_to_response(kb)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新知识库失败: {str(e)}")


@router.delete("/{kb_id}")
def delete_knowledge_base(kb_id: str, db: Session = Depends(get_db)):
    """删除知识库"""
    if kb_id == 'default':
        raise HTTPException(status_code=400, detail="默认知识库不能删除")
    
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    try:
        db.delete(kb)
        db.commit()
        return {"message": "知识库删除成功"}
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除知识库失败: {str(e)}")


class UploadDocumentResponse(BaseModel):
    """上传文档响应"""
    success: bool
    document_id: str = ""
    filename: str
    segments_count: int = 0
    message: str = ""


# 上传文件存储目录
UPLOAD_DIR = "uploads"


@router.post("/{kb_id}/documents", response_model=UploadDocumentResponse)
async def upload_document_to_kb(
    kb_id: str,
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    """
    上传文档到指定知识库
    
    支持的格式: PDF, DOCX, TXT, MD, HTML, CSV
    文档会自动进行向量化处理
    """
    from app.models.policy_document import PolicyDocument
    from app.services.document_parser import extract_text_from_file
    from app.services.vectorization import get_vectorization_service
    from app.models.system_config import SystemConfig
    import uuid
    import re
    import os
    import asyncio
    
    # 检查知识库是否存在
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    try:
        # 读取文件内容
        content = await file.read()
        filename = file.filename or "unknown"
        
        # 生成唯一的文档ID
        doc_uuid = str(uuid.uuid4())
        
        # 保存原始文件到磁盘
        kb_upload_dir = os.path.join(UPLOAD_DIR, kb_id)
        os.makedirs(kb_upload_dir, exist_ok=True)
        
        # 使用 doc_uuid 作为文件名前缀，保留原始扩展名
        file_ext = os.path.splitext(filename)[1] if '.' in filename else ''
        saved_filename = f"{doc_uuid}{file_ext}"
        saved_path = os.path.join(kb_upload_dir, saved_filename)
        
        with open(saved_path, 'wb') as f:
            f.write(content)
        
        # 提取文本
        text = extract_text_from_file(content, filename)
        
        if not text.strip():
            # 删除已保存的文件
            if os.path.exists(saved_path):
                os.remove(saved_path)
            return UploadDocumentResponse(
                success=False,
                filename=filename,
                message="文档内容为空"
            )
        
        # 应用预处理规则
        if kb.remove_extra_spaces:
            text = re.sub(r'\s+', ' ', text)
        
        if kb.remove_urls:
            text = re.sub(r'https?://[^\s]+', '', text)
            text = re.sub(r'[\w.-]+@[\w.-]+\.\w+', '', text)
        
        # source_url 格式: file://{kb_id}/{doc_uuid}/{original_filename}
        source_url = f"file://{kb_id}/{doc_uuid}/{filename}"
        
        # 创建文档记录
        doc = PolicyDocument(
            title=filename.rsplit('.', 1)[0] if '.' in filename else filename,
            content=text,
            source_url=source_url,
            source_department=kb.name,
            source_type='upload',  # 标记为上传的文档
            knowledge_base_id=kb_id,
            status='active'
        )
        
        db.add(doc)
        
        # 更新知识库文档数量
        kb.document_count = db.query(PolicyDocument).filter(
            PolicyDocument.knowledge_base_id == kb_id
        ).count() + 1
        
        db.commit()
        db.refresh(doc)
        
        # 获取向量化配置
        config_data = _get_vector_config(db)
        
        vectorization_success = False
        vectorization_message = ""
        segments_count = 0
        
        if config_data:
            if config_data.get('enabled', False):
                xinference_url = config_data.get('xinference_url', '')
                embedding_model = config_data.get('embedding_model', '')
                provider = config_data.get('provider', 'xinference')
                api_key = config_data.get('api_key', '')
                api_base_url = config_data.get('api_base_url', '')
                
                if (xinference_url and embedding_model) or (provider in ['siliconflow', 'openai'] and api_key):
                    try:
                        # 获取向量化服务
                        vectorization_service = await get_vectorization_service(
                            xinference_url=xinference_url,
                            embedding_model=embedding_model,
                            provider=provider,
                            api_key=api_key,
                            api_base_url=api_base_url
                        )
                        
                        # 使用分段处理器对文档进行分段
                        from app.services.chunk_processor import ChunkProcessor, ChunkConfig
                        
                        chunk_processor = ChunkProcessor()
                        chunk_config = ChunkConfig(
                            segment_identifier=kb.segment_identifier or '\n\n',
                            max_segment_length=kb.max_segment_length or 500,
                            overlap_length=kb.overlap_length or 50
                        )
                        
                        # 分段文档
                        chunks = chunk_processor.chunk_general(
                            text=text,
                            document_id=str(doc.id),
                            config=chunk_config,
                            metadata={
                                'knowledge_base_id': kb_id,
                                'title': doc.title,
                                'source_type': 'upload',
                                'filename': filename
                            }
                        )
                        
                        if chunks:
                            # 批量向量化分段
                            chunk_texts = [chunk.content for chunk in chunks]
                            stats = await vectorization_service.index_document_chunks(
                                doc_id=str(doc.id),
                                chunks=chunk_texts,
                                metadata={
                                    'knowledge_base_id': kb_id,
                                    'title': doc.title,
                                    'source_type': 'upload',
                                    'filename': filename
                                }
                            )
                            
                            segments_count = stats.get('success', 0)
                            if segments_count > 0:
                                vectorization_success = True
                                vectorization_message = f"，向量化成功 ({segments_count} 个分段)"
                            else:
                                vectorization_message = "，向量化失败"
                        else:
                            # 如果分段失败，使用整个文档
                            doc_text = f"{doc.title}\n{text}"
                            success = await vectorization_service.index_document(
                                doc_id=str(doc.id),
                                text=doc_text,
                                metadata={
                                    'knowledge_base_id': kb_id,
                                    'title': doc.title,
                                    'source_type': 'upload',
                                    'filename': filename
                                }
                            )
                            if success:
                                vectorization_success = True
                                segments_count = 1
                                vectorization_message = "，向量化成功"
                            else:
                                vectorization_message = "，向量化失败"
                            
                    except Exception as e:
                        import logging
                        logging.error(f"向量化失败: {e}")
                        vectorization_message = f"，向量化失败: {str(e)}"
                else:
                    vectorization_message = "，向量化配置不完整"
            else:
                vectorization_message = "，向量检索未启用"
        else:
            vectorization_message = "，未配置向量检索"
        
        return UploadDocumentResponse(
            success=True,
            document_id=str(doc.id),
            filename=filename,
            segments_count=segments_count,
            message=f"文档上传成功{vectorization_message}"
        )
        
    except ValueError as e:
        return UploadDocumentResponse(
            success=False,
            filename=file.filename or "unknown",
            message=f"不支持的文件格式: {str(e)}"
        )
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"上传文档失败: {str(e)}")



@router.get("/{kb_id}/documents/{doc_id}/download")
async def download_document(
    kb_id: str,
    doc_id: str,
    db: Session = Depends(get_db)
):
    """
    下载知识库中的文档
    
    对于上传的文档，返回文档内容作为文本文件下载
    """
    from app.models.policy_document import PolicyDocument
    import uuid as uuid_module
    
    # 检查知识库是否存在
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    # 将字符串 doc_id 转换为 UUID
    try:
        doc_uuid = uuid_module.UUID(doc_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的文档ID格式")
    
    # 获取文档
    doc = db.query(PolicyDocument).filter(
        PolicyDocument.id == doc_uuid,
        PolicyDocument.knowledge_base_id == kb_id
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    # 从 source_url 提取原始文件名
    filename = doc.title
    if doc.source_url and doc.source_url.startswith("file://"):
        # source_url 格式: file://{kb_id}/{uuid}/{filename}
        parts = doc.source_url.split("/")
        if len(parts) >= 4:
            filename = parts[-1]
    
    # 如果文件名没有扩展名，添加 .txt
    if "." not in filename:
        filename = f"{filename}.txt"
    
    # 创建文件流
    content_bytes = doc.content.encode('utf-8')
    file_stream = io.BytesIO(content_bytes)
    
    # 确定 MIME 类型
    mime_type = "text/plain; charset=utf-8"
    if filename.lower().endswith('.md'):
        mime_type = "text/markdown; charset=utf-8"
    elif filename.lower().endswith('.html') or filename.lower().endswith('.htm'):
        mime_type = "text/html; charset=utf-8"
    elif filename.lower().endswith('.csv'):
        mime_type = "text/csv; charset=utf-8"
    
    # 对文件名进行 URL 编码以支持中文
    from urllib.parse import quote
    encoded_filename = quote(filename, safe='')
    
    # 返回文件下载响应
    return StreamingResponse(
        file_stream,
        media_type=mime_type,
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}",
            "Content-Length": str(len(content_bytes))
        }
    )


@router.get("/{kb_id}/documents/{doc_id}")
async def get_document_detail(
    kb_id: str,
    doc_id: str,
    db: Session = Depends(get_db)
):
    """
    获取文档详情
    """
    from app.models.policy_document import PolicyDocument
    import uuid as uuid_module
    
    # 检查知识库是否存在
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    # 将字符串 doc_id 转换为 UUID
    try:
        doc_uuid = uuid_module.UUID(doc_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的文档ID格式")
    
    # 获取文档
    doc = db.query(PolicyDocument).filter(
        PolicyDocument.id == doc_uuid,
        PolicyDocument.knowledge_base_id == kb_id
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    return {
        "id": str(doc.id),
        "title": doc.title,
        "content": doc.content,
        "source_url": doc.source_url,
        "source_type": doc.source_type,
        "source_department": doc.source_department,
        "publish_date": doc.publish_date.isoformat() if doc.publish_date else None,
        "crawl_date": doc.crawl_date.isoformat() if doc.crawl_date else None,
        "knowledge_base_id": doc.knowledge_base_id
    }


class VectorizeResponse(BaseModel):
    """向量化响应"""
    success: bool
    total: int = 0
    vectorized: int = 0
    failed: int = 0
    message: str = ""


@router.post("/{kb_id}/vectorize")
async def vectorize_knowledge_base(
    kb_id: str,
    db: Session = Depends(get_db)
):
    """
    对知识库中的所有文档进行向量化
    
    用于重新向量化或首次向量化已有文档
    """
    from app.models.policy_document import PolicyDocument
    from app.services.vectorization import get_vectorization_service
    
    # 检查知识库是否存在
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    # 获取向量化配置
    config_data = _get_vector_config(db)
    
    if not config_data:
        return VectorizeResponse(
            success=False,
            message="未配置向量检索"
        )
    
    if not config_data.get('enabled', False):
        return VectorizeResponse(
            success=False,
            message="向量检索未启用"
        )
    
    xinference_url = config_data.get('xinference_url', '')
    embedding_model = config_data.get('embedding_model', '')
    
    if not xinference_url or not embedding_model:
        return VectorizeResponse(
            success=False,
            message="向量化配置不完整"
        )
    
    # 获取知识库中的所有文档
    documents = db.query(PolicyDocument).filter(
        PolicyDocument.knowledge_base_id == kb_id
    ).all()
    
    if not documents:
        return VectorizeResponse(
            success=True,
            total=0,
            vectorized=0,
            failed=0,
            message="知识库中没有文档"
        )
    
    try:
        # 获取向量化服务
        vectorization_service = await get_vectorization_service(
            xinference_url=xinference_url,
            embedding_model=embedding_model
        )
        
        vectorized_count = 0
        failed_count = 0
        
        for doc in documents:
            try:
                # 组合文档文本
                doc_text = f"{doc.title}\n{doc.content}"
                
                # 执行向量化
                success = await vectorization_service.index_document(
                    doc_id=str(doc.id),
                    text=doc_text,
                    metadata={
                        'knowledge_base_id': kb_id,
                        'title': doc.title,
                        'source_type': doc.source_type or 'unknown',
                        'source_url': doc.source_url or ''
                    }
                )
                
                if success:
                    vectorized_count += 1
                else:
                    failed_count += 1
                    
            except Exception as e:
                import logging
                logging.error(f"文档 {doc.id} 向量化失败: {e}")
                failed_count += 1
        
        return VectorizeResponse(
            success=True,
            total=len(documents),
            vectorized=vectorized_count,
            failed=failed_count,
            message=f"向量化完成: {vectorized_count} 成功, {failed_count} 失败"
        )
        
    except Exception as e:
        import logging
        logging.error(f"知识库向量化失败: {e}")
        return VectorizeResponse(
            success=False,
            total=len(documents),
            message=f"向量化失败: {str(e)}"
        )


@router.post("/{kb_id}/documents/{doc_id}/vectorize")
async def vectorize_document(
    kb_id: str,
    doc_id: str,
    db: Session = Depends(get_db)
):
    """
    对单个文档进行向量化
    """
    from app.models.policy_document import PolicyDocument
    from app.services.vectorization import get_vectorization_service
    from app.models.system_config import SystemConfig
    import uuid as uuid_module
    import json
    
    # 检查知识库是否存在
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    # 将字符串 doc_id 转换为 UUID
    try:
        doc_uuid = uuid_module.UUID(doc_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的文档ID格式")
    
    # 获取文档
    doc = db.query(PolicyDocument).filter(
        PolicyDocument.id == doc_uuid,
        PolicyDocument.knowledge_base_id == kb_id
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    # 获取向量化配置
    config_data = _get_vector_config(db)
    
    if not config_data:
        return {"success": False, "message": "未配置向量检索"}
    
    if not config_data.get('enabled', False):
        return {"success": False, "message": "向量检索未启用"}
    
    xinference_url = config_data.get('xinference_url', '')
    embedding_model = config_data.get('embedding_model', '')
    
    if not xinference_url or not embedding_model:
        return {"success": False, "message": "向量化配置不完整"}
    
    try:
        # 获取向量化服务
        vectorization_service = await get_vectorization_service(
            xinference_url=xinference_url,
            embedding_model=embedding_model
        )
        
        # 组合文档文本
        doc_text = f"{doc.title}\n{doc.content}"
        
        # 执行向量化
        success = await vectorization_service.index_document(
            doc_id=str(doc.id),
            text=doc_text,
            metadata={
                'knowledge_base_id': kb_id,
                'title': doc.title,
                'source_type': doc.source_type or 'unknown',
                'source_url': doc.source_url or ''
            }
        )
        
        if success:
            return {"success": True, "message": "文档向量化成功"}
        else:
            return {"success": False, "message": "文档向量化失败"}
            
    except Exception as e:
        import logging
        logging.error(f"文档向量化失败: {e}")
        return {"success": False, "message": f"向量化失败: {str(e)}"}


class VectorizeStatusResponse(BaseModel):
    """向量化状态响应"""
    status: str  # idle, processing, completed, failed
    total: int = 0
    processed: int = 0
    failed: int = 0
    message: str = ""
    # 新增字段
    stage: str = ""
    percentage: float = 0.0


class RAGProcessResponse(BaseModel):
    """RAG 处理响应"""
    success: bool
    total: int = 0
    processed: int = 0
    failed: int = 0
    chunks_total: int = 0
    vectorized_total: int = 0
    message: str = ""


@router.post("/{kb_id}/rag-process", response_model=RAGProcessResponse)
async def rag_process_knowledge_base(
    kb_id: str,
    force: bool = False,
    db: Session = Depends(get_db)
):
    """
    对知识库中的所有文档进行 RAG 处理
    
    包括：数据清洗、分段、向量化
    
    Args:
        kb_id: 知识库ID
        force: 是否强制重新处理
    """
    from app.services.rag_processor import RAGProcessor
    
    # 检查知识库是否存在
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    try:
        processor = RAGProcessor(db)
        result = await processor.process_knowledge_base(kb_id, force)
        
        return RAGProcessResponse(
            success=result['success'],
            total=result['total'],
            processed=result['processed'],
            failed=result['failed'],
            chunks_total=result['chunks_total'],
            vectorized_total=result['vectorized_total'],
            message=f"RAG 处理完成: {result['processed']}/{result['total']} 文档成功, "
                    f"{result['chunks_total']} 个分段, {result['vectorized_total']} 个已向量化"
        )
        
    except Exception as e:
        import logging
        logging.error(f"RAG 处理失败: {e}")
        return RAGProcessResponse(
            success=False,
            message=f"RAG 处理失败: {str(e)}"
        )


@router.post("/{kb_id}/documents/{doc_id}/rag-process")
async def rag_process_document(
    kb_id: str,
    doc_id: str,
    db: Session = Depends(get_db)
):
    """
    对单个文档进行 RAG 处理
    
    包括：数据清洗、分段、向量化
    """
    from app.models.policy_document import PolicyDocument
    from app.services.rag_processor import RAGProcessor
    import uuid as uuid_module
    
    # 检查知识库是否存在
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    # 将字符串 doc_id 转换为 UUID
    try:
        doc_uuid = uuid_module.UUID(doc_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的文档ID格式")
    
    # 获取文档
    doc = db.query(PolicyDocument).filter(
        PolicyDocument.id == doc_uuid,
        PolicyDocument.knowledge_base_id == kb_id
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    try:
        processor = RAGProcessor(db)
        result = await processor.process_document(doc)
        
        return {
            "success": result['success'],
            "doc_id": result['doc_id'],
            "chunks_count": result['chunks_count'],
            "vectorized_count": result['vectorized_count'],
            "message": result['message']
        }
        
    except Exception as e:
        import logging
        logging.error(f"文档 RAG 处理失败: {e}")
        return {
            "success": False,
            "doc_id": doc_id,
            "message": f"RAG 处理失败: {str(e)}"
        }
    task_id: str = ""


# 存储向量化任务状态的内存缓存
_vectorize_status_cache: dict = {}
# 存储任务ID到知识库ID的映射
_task_kb_mapping: dict = {}


@router.get("/{kb_id}/vectorize/status")
async def get_vectorize_status(
    kb_id: str,
    db: Session = Depends(get_db)
):
    """
    获取知识库向量化状态
    """
    import logging
    import traceback
    logger = logging.getLogger(__name__)
    
    try:
        # 检查知识库是否存在
        kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
        if not kb:
            raise HTTPException(status_code=404, detail="知识库不存在")
        
        # 首先尝试从新的进度追踪器获取状态
        task_id = _task_kb_mapping.get(kb_id)
        logger.info(f"获取向量化状态: kb_id={kb_id}, task_id={task_id}")
        
        if task_id:
            try:
                from app.services.progress_tracker import get_task_status
                progress = get_task_status(task_id, kb_id)
                if progress:
                    status_value = progress.status if isinstance(progress.status, str) else progress.status.value
                    logger.info(f"进度状态: status={status_value}, percentage={progress.percentage}")
                    
                    success_count = progress.processed_documents
                    failed_count = progress.failed_chunks
                    
                    if status_value == 'completed' and success_count == 0 and progress.processed_chunks > 0:
                        success_count = progress.processed_chunks - failed_count
                    
                    return VectorizeStatusResponse(
                        status=status_value,
                        total=progress.total_documents or progress.total_chunks,
                        processed=success_count,
                        failed=failed_count,
                        message=progress.stage_message,
                        stage=status_value,
                        percentage=progress.percentage,
                        task_id=task_id
                    )
            except Exception as e:
                logger.warning(f"获取进度追踪器状态失败: {e}")
                traceback.print_exc()
        
        # 回退到旧的缓存
        status = _vectorize_status_cache.get(kb_id, {
            'status': 'idle',
            'total': 0,
            'processed': 0,
            'failed': 0,
            'message': ''
        })
        logger.info(f"使用缓存状态: {status}")
        
        return VectorizeStatusResponse(**status)
    except Exception as e:
        logger.error(f"获取状态发生未知错误: {e}")
        traceback.print_exc()
        return VectorizeStatusResponse(
            status="failed",
            message=f"服务器内部错误: {str(e)}",
            stage="failed"
        )


@router.post("/{kb_id}/vectorize/start")
async def start_vectorize_knowledge_base(
    kb_id: str,
    db: Session = Depends(get_db)
):
    """
    开始对知识库进行向量化（异步）
    
    使用线程池执行，确保任务不会因请求结束而丢失
    返回任务状态，前端可以轮询 /vectorize/status 获取进度
    """
    from app.models.policy_document import PolicyDocument
    from app.models.system_config import SystemConfig
    from app.tasks.indexing_tasks import start_indexing_task
    
    # 检查知识库是否存在
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    # 检查是否已经在处理中
    task_id = _task_kb_mapping.get(kb_id)
    if task_id:
        try:
            from app.services.progress_tracker import get_task_status
            progress = get_task_status(task_id, kb_id)
            if progress and progress.status in ['waiting', 'parsing', 'cleaning', 'splitting', 'indexing', 'processing']:
                return {"success": False, "message": "向量化任务正在进行中", "task_id": task_id}
        except Exception:
            pass
    
    current_status = _vectorize_status_cache.get(kb_id, {})
    if current_status.get('status') == 'processing':
        return {"success": False, "message": "向量化任务正在进行中"}
    
    # 获取向量化配置
    config_data = _get_vector_config(db)
    
    if not config_data:
        _vectorize_status_cache[kb_id] = {
            'status': 'failed',
            'total': 0,
            'processed': 0,
            'failed': 0,
            'message': '未配置向量检索'
        }
        return {"success": False, "message": "未配置向量检索"}
    
    if not config_data.get('enabled', False):
        _vectorize_status_cache[kb_id] = {
            'status': 'failed',
            'total': 0,
            'processed': 0,
            'failed': 0,
            'message': '向量检索未启用'
        }
        return {"success": False, "message": "向量检索未启用"}
    
    # 获取配置参数
    provider = config_data.get('provider', 'xinference')
    xinference_url = config_data.get('xinference_url', '')
    embedding_model = config_data.get('embedding_model', '')
    api_key = config_data.get('api_key', '')
    api_base_url = config_data.get('api_base_url', 'https://api.siliconflow.cn/v1')
    
    # 根据provider检查必要配置
    if provider in ['siliconflow', 'openai']:
        if not api_key:
            _vectorize_status_cache[kb_id] = {
                'status': 'failed',
                'total': 0,
                'processed': 0,
                'failed': 0,
                'message': 'API密钥未配置'
            }
            return {"success": False, "message": "API密钥未配置"}
        if not embedding_model:
            _vectorize_status_cache[kb_id] = {
                'status': 'failed',
                'total': 0,
                'processed': 0,
                'failed': 0,
                'message': 'Embedding模型未配置'
            }
            return {"success": False, "message": "Embedding模型未配置"}
    else:
        # Xinference
        if not xinference_url or not embedding_model:
            _vectorize_status_cache[kb_id] = {
                'status': 'failed',
                'total': 0,
                'processed': 0,
                'failed': 0,
                'message': '向量化配置不完整'
            }
            return {"success": False, "message": "向量化配置不完整"}
    
    # 获取知识库中的所有文档数量
    doc_count = db.query(PolicyDocument).filter(
        PolicyDocument.knowledge_base_id == kb_id
    ).count()
    
    if doc_count == 0:
        _vectorize_status_cache[kb_id] = {
            'status': 'completed',
            'total': 0,
            'processed': 0,
            'failed': 0,
            'message': '知识库中没有文档'
        }
        return {"success": True, "message": "知识库中没有文档", "total": 0}
    
    # 使用新的索引任务系统
    result = start_indexing_task(
        knowledge_base_id=kb_id,
        document_ids=None,  # 处理全部文档
        config={
            'xinference_url': xinference_url,
            'embedding_model': embedding_model
        },
        use_celery=False  # 暂时不使用 Celery，使用线程
    )
    
    if result.get('success'):
        task_id = result.get('task_id', '')
        _task_kb_mapping[kb_id] = task_id
        
        # 同时更新旧的缓存以保持兼容
        _vectorize_status_cache[kb_id] = {
            'status': 'processing',
            'total': doc_count,
            'processed': 0,
            'failed': 0,
            'message': '正在向量化...'
        }
        
        return {
            "success": True,
            "message": "向量化任务已启动",
            "total": doc_count,
            "task_id": task_id
        }
    else:
        return {
            "success": False,
            "message": result.get('message', '启动任务失败')
        }



# ============ 文档列表和管理 API ============

class DocumentItem(BaseModel):
    """文档列表项"""
    id: str
    title: str
    word_count: int
    source_type: str
    source_url: str
    publish_date: Optional[str] = None
    created_at: str
    status: str


class DocumentListResponse(BaseModel):
    """文档列表响应"""
    items: List[DocumentItem]
    total: int
    page: int
    page_size: int


@router.get("/{kb_id}/docs", response_model=DocumentListResponse)
def list_documents(
    kb_id: str,
    page: int = 1,
    page_size: int = 20,
    keyword: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    获取知识库中的文档列表
    
    支持分页和关键词搜索
    """
    from app.models.policy_document import PolicyDocument
    
    # 检查知识库是否存在
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    # 构建查询
    query = db.query(PolicyDocument).filter(
        PolicyDocument.knowledge_base_id == kb_id
    )
    
    # 关键词搜索 - 支持标题、文档链接、来源站点
    if keyword and keyword.strip():
        keyword = keyword.strip()
        from sqlalchemy import or_
        query = query.filter(
            or_(
                PolicyDocument.title.ilike(f"%{keyword}%"),
                PolicyDocument.source_url.ilike(f"%{keyword}%"),
                PolicyDocument.source_department.ilike(f"%{keyword}%")
            )
        )
    
    # 获取总数
    total = query.count()
    
    # 分页
    offset = (page - 1) * page_size
    documents = query.order_by(PolicyDocument.crawl_date.desc()).offset(offset).limit(page_size).all()
    
    # 转换为响应格式
    items = []
    for doc in documents:
        # 计算字数
        word_count = len(doc.content) if doc.content else 0
        
        items.append(DocumentItem(
            id=str(doc.id),
            title=doc.title,
            word_count=word_count,
            source_type=doc.source_type or 'unknown',
            source_url=doc.source_url or '',
            publish_date=doc.publish_date.isoformat() if doc.publish_date else None,
            created_at=doc.crawl_date.isoformat() if doc.crawl_date else '',
            status=doc.status or 'active'
        ))
    
    return DocumentListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size
    )


class UpdateDocumentRequest(BaseModel):
    """更新文档请求"""
    title: Optional[str] = Field(None, min_length=1, max_length=500, description="文档标题")
    enabled: Optional[bool] = Field(None, description="是否启用")


@router.patch("/{kb_id}/doc/{doc_id}")
def update_document_in_kb(
    kb_id: str,
    doc_id: str,
    data: UpdateDocumentRequest,
    db: Session = Depends(get_db)
):
    """
    更新知识库中的文档（标题、启用状态等）
    """
    from app.models.policy_document import PolicyDocument
    import uuid as uuid_module
    
    # 检查知识库是否存在
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    # 将字符串 doc_id 转换为 UUID
    try:
        doc_uuid = uuid_module.UUID(doc_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的文档ID格式")
    
    # 获取文档
    doc = db.query(PolicyDocument).filter(
        PolicyDocument.id == doc_uuid,
        PolicyDocument.knowledge_base_id == kb_id
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    try:
        # 更新标题
        if data.title is not None:
            doc.title = data.title
        
        # 更新启用状态（使用 status 字段）
        if data.enabled is not None:
            doc.status = 'active' if data.enabled else 'disabled'
        
        db.commit()
        db.refresh(doc)
        
        return {
            "success": True,
            "message": "文档更新成功",
            "document": {
                "id": str(doc.id),
                "title": doc.title,
                "status": doc.status
            }
        }
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"更新文档失败: {str(e)}")


@router.delete("/{kb_id}/doc/{doc_id}")
def delete_document_from_kb(
    kb_id: str,
    doc_id: str,
    db: Session = Depends(get_db)
):
    """
    从知识库中删除文档
    
    支持级联删除：
    - 删除默认知识库文档时，自动删除智能默认知识库中对应的文档
    - 删除智能默认知识库文档时，自动删除默认知识库中对应的文档
    """
    from app.models.policy_document import PolicyDocument
    from app.services.knowledge_base import KnowledgeBaseService
    import uuid as uuid_module
    import logging
    
    logger = logging.getLogger(__name__)
    
    # 检查知识库是否存在
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    # 将字符串 doc_id 转换为 UUID
    try:
        doc_uuid = uuid_module.UUID(doc_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的文档ID格式")
    
    # 获取文档
    doc = db.query(PolicyDocument).filter(
        PolicyDocument.id == doc_uuid,
        PolicyDocument.knowledge_base_id == kb_id
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    try:
        # 使用 KnowledgeBaseService 的删除方法，支持级联删除
        kb_service = KnowledgeBaseService(db)
        kb_service.delete_document(doc_uuid)
        
        # 更新两个知识库的文档数量
        # 更新当前知识库
        kb.document_count = db.query(PolicyDocument).filter(
            PolicyDocument.knowledge_base_id == kb_id
        ).count()
        if kb.document_count < 0:
            kb.document_count = 0
        
        # 如果是默认知识库，也更新智能默认知识库的计数
        if kb_id == 'default':
            smart_kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == 'smart_default').first()
            if smart_kb:
                smart_kb.document_count = db.query(PolicyDocument).filter(
                    PolicyDocument.knowledge_base_id == 'smart_default'
                ).count()
                if smart_kb.document_count < 0:
                    smart_kb.document_count = 0
        
        # 如果是智能默认知识库，也更新默认知识库的计数
        elif kb_id == 'smart_default':
            default_kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == 'default').first()
            if default_kb:
                default_kb.document_count = db.query(PolicyDocument).filter(
                    PolicyDocument.knowledge_base_id == 'default'
                ).count()
                if default_kb.document_count < 0:
                    default_kb.document_count = 0
        
        db.commit()
        
        logger.info(f"文档删除成功: {doc_id} (知识库: {kb_id})")
        return {"success": True, "message": "文档删除成功"}
    except Exception as e:
        db.rollback()
        logger.error(f"删除文档失败: {doc_id}, 错误: {e}")
        raise HTTPException(status_code=500, detail=f"删除文档失败: {str(e)}")


# ============ 召回测试 API ============

class RecallTestParams(BaseModel):
    """召回测试参数"""
    query: str = Field(..., min_length=1, max_length=200, description="查询文本")
    retrieval_mode: str = Field(default='vector', description="检索模式: vector, fulltext, hybrid")
    top_k: int = Field(default=5, ge=1, le=20, description="返回结果数量")
    score_threshold: float = Field(default=0.0, ge=0, le=1, description="分数阈值")
    enable_score_threshold: bool = Field(default=False, description="是否启用分数阈值")
    enable_rerank: bool = Field(default=True, description="是否启用重排序")
    rerank_model: Optional[str] = Field(default='bge-reranker-v2-m3', description="重排序模型")
    hybrid_mode: Optional[str] = Field(default='rerank', description="混合检索模式: weight, rerank")
    semantic_weight: Optional[float] = Field(default=0.7, ge=0, le=1, description="语义权重")


class RecallResult(BaseModel):
    """召回结果项"""
    content: str
    score: float
    document_id: str
    document_title: str
    hit_count: int = 0  # 命中次数
    word_count: int = 0  # 字符数
    index_position: int = 0  # 索引位置


class RecallTestResponse(BaseModel):
    """召回测试响应"""
    results: List[RecallResult]
    elapsed_ms: float
    total: int
    history_id: Optional[str] = None  # 历史记录ID


class RecallHistoryItem(BaseModel):
    """召回测试历史记录项"""
    id: str
    query_text: str
    retrieval_mode: str
    result_count: int
    created_at: str


class RecallHistoryListResponse(BaseModel):
    """召回测试历史记录列表响应"""
    items: List[RecallHistoryItem]
    total: int


@router.get("/{kb_id}/recall-history", response_model=RecallHistoryListResponse)
def get_recall_history(
    kb_id: str,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """
    获取召回测试历史记录
    """
    from app.models.recall_test_history import RecallTestHistory
    
    # 检查知识库是否存在
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    # 获取历史记录
    history = db.query(RecallTestHistory).filter(
        RecallTestHistory.knowledge_base_id == kb_id
    ).order_by(RecallTestHistory.created_at.desc()).limit(limit).all()
    
    items = []
    for h in history:
        items.append(RecallHistoryItem(
            id=str(h.id),
            query_text=h.query_text[:50] + '...' if len(h.query_text) > 50 else h.query_text,
            retrieval_mode=h.retrieval_mode,
            result_count=h.result_count,
            created_at=h.created_at.strftime('%Y-%m-%d %H:%M') if h.created_at else ''
        ))
    
    return RecallHistoryListResponse(
        items=items,
        total=len(items)
    )


@router.get("/{kb_id}/recall-history/{history_id}")
def get_recall_history_detail(
    kb_id: str,
    history_id: str,
    db: Session = Depends(get_db)
):
    """
    获取召回测试历史记录详情
    """
    from app.models.recall_test_history import RecallTestHistory
    import uuid as uuid_module
    
    # 检查知识库是否存在
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    # 将字符串转换为 UUID
    try:
        history_uuid = uuid_module.UUID(history_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的历史记录ID格式")
    
    # 获取历史记录
    history = db.query(RecallTestHistory).filter(
        RecallTestHistory.id == history_uuid,
        RecallTestHistory.knowledge_base_id == kb_id
    ).first()
    
    if not history:
        raise HTTPException(status_code=404, detail="历史记录不存在")
    
    return {
        "id": str(history.id),
        "query_text": history.query_text,
        "retrieval_mode": history.retrieval_mode,
        "top_k": history.top_k,
        "score_threshold": history.score_threshold,
        "result_count": history.result_count,
        "elapsed_ms": history.elapsed_ms,
        "results": history.results or [],
        "created_at": history.created_at.strftime('%Y-%m-%d %H:%M:%S') if history.created_at else ''
    }


@router.post("/{kb_id}/recall-test", response_model=RecallTestResponse)
async def recall_test(
    kb_id: str,
    params: RecallTestParams,
    db: Session = Depends(get_db)
):
    """
    对知识库进行召回测试
    
    支持三种检索模式:
    - vector: 向量检索
    - fulltext: 全文检索 (BM25)
    - hybrid: 混合检索 (向量 + 全文)
    """
    import time
    from app.models.policy_document import PolicyDocument
    from app.models.recall_test_history import RecallTestHistory
    
    # 检查知识库是否存在
    kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
    if not kb:
        raise HTTPException(status_code=404, detail="知识库不存在")
    
    start_time = time.time()
    results = []
    
    # 获取向量化配置
    config_data = _get_vector_config(db)
    
    # 计算实际使用的分数阈值
    actual_threshold = params.score_threshold if params.enable_score_threshold else 0.0
    
    # 全文检索函数
    def do_fulltext_search(query_text: str, limit: int) -> list:
        """执行全文检索"""
        query = db.query(PolicyDocument).filter(
            PolicyDocument.knowledge_base_id == kb_id,
            PolicyDocument.title.ilike(f"%{query_text}%") | 
            PolicyDocument.content.ilike(f"%{query_text}%")
        ).limit(limit).all()
        
        fulltext_results = []
        for idx, doc in enumerate(query):
            content = doc.content or ''
            pos = content.lower().find(query_text.lower())
            if pos >= 0:
                start = max(0, pos - 100)
                end = min(len(content), pos + len(query_text) + 200)
                snippet = content[start:end]
                if start > 0:
                    snippet = '...' + snippet
                if end < len(content):
                    snippet = snippet + '...'
            else:
                snippet = content[:300] + '...' if len(content) > 300 else content
            
            # 计算命中次数作为分数依据
            hit_count = content.lower().count(query_text.lower())
            # 简单的 BM25 风格分数计算
            score = min(0.9, 0.3 + hit_count * 0.1)
            
            fulltext_results.append({
                'content': snippet,
                'score': score,
                'document_id': str(doc.id),
                'document_title': doc.title,
                'hit_count': hit_count,
                'word_count': len(content),
                'index_position': idx + 1
            })
        
        return fulltext_results
    
    # 向量检索函数
    async def do_vector_search(query_text: str, limit: int) -> list:
        """执行向量检索"""
        from app.services.vectorization import get_vectorization_service
        from app.models.policy_document import PolicyDocument
        import uuid as uuid_module
        import logging
        
        # 获取向量化配置
        xinference_url = config_data.get('xinference_url', '')
        embedding_model = config_data.get('embedding_model', '')
        provider = config_data.get('provider', 'xinference')
        api_key = config_data.get('api_key', '')
        api_base_url = config_data.get('api_base_url', '')
        
        # 获取向量化服务
        vectorization_service = await get_vectorization_service(
            xinference_url=xinference_url,
            embedding_model=embedding_model,
            provider=provider,
            api_key=api_key,
            api_base_url=api_base_url
        )
        
        # 执行向量搜索，过滤知识库ID
        search_results = await vectorization_service.search_similar(
            query=query_text,
            top_k=limit,
            filter_conditions={'knowledge_base_id': kb_id}
        )
        
        vector_results = []
        for idx, item in enumerate(search_results):
            # 获取分段内容 - 这是向量化时存储的文本
            content = item.get('text', '')
            doc_id = item.get('doc_id', '')
            chunk_index = item.get('chunk_index', 0)
            metadata = item.get('metadata', {})
            
            # 尝试从 metadata 获取标题
            doc_title = metadata.get('title', '')
            
            # 解析文档ID - 处理各种可能的格式
            original_doc_id = doc_id
            valid_uuid = None
            
            # 尝试直接解析为 UUID
            if doc_id:
                try:
                    valid_uuid = uuid_module.UUID(doc_id)
                    original_doc_id = str(valid_uuid)
                except ValueError:
                    # 如果 doc_id 包含下划线，尝试提取原始 ID
                    if '_' in doc_id:
                        parts = doc_id.rsplit('_', 1)
                        if len(parts) == 2:
                            potential_uuid = parts[0]
                            try:
                                valid_uuid = uuid_module.UUID(potential_uuid)
                                original_doc_id = str(valid_uuid)
                            except ValueError:
                                pass
            
            # 如果有有效的 UUID，尝试从数据库获取文档信息
            if valid_uuid and not doc_title:
                try:
                    doc = db.query(PolicyDocument).filter(PolicyDocument.id == valid_uuid).first()
                    if doc:
                        doc_title = doc.title
                        original_doc_id = str(doc.id)
                except Exception as e:
                    logging.warning(f"查询文档失败: {e}")
            
            # 如果仍然没有标题，使用 metadata 中的信息或默认值
            if not doc_title:
                doc_title = metadata.get('filename', '') or metadata.get('title', '') or '未知文档'
            
            # 如果没有有效的 UUID，使用原始 doc_id（可能是旧数据）
            # 但标记为无效，前端可以据此决定是否显示"打开"按钮
            vector_results.append({
                'content': content[:500] if content else '',
                'score': round(item.get('score', 0), 4),
                'document_id': original_doc_id if valid_uuid else '',  # 无效 UUID 返回空字符串
                'document_title': doc_title,
                'hit_count': 1,
                'word_count': len(content) if content else 0,
                'index_position': idx + 1,
                'chunk_index': chunk_index
            })
        
        return vector_results
    
    # 根据检索模式执行检索
    if params.retrieval_mode == 'fulltext':
        # 纯全文检索
        raw_results = do_fulltext_search(params.query, params.top_k * 2)
        
        # 如果启用 Rerank，对结果重排序
        if params.enable_rerank and len(raw_results) > 0:
            try:
                from app.services.retrieval import RetrievalService
                retrieval_service = RetrievalService(db)
                raw_results = await retrieval_service.rerank_results(
                    query=params.query,
                    results=raw_results,
                    top_k=params.top_k
                )
            except Exception as e:
                import logging
                logging.warning(f"Rerank 失败，使用原始排序: {e}")
        
        # 取 top_k 个结果
        raw_results = raw_results[:params.top_k]
        
    elif params.retrieval_mode == 'hybrid':
        # 混合检索
        if not config_data or not config_data.get('enabled', False):
            # 向量检索未启用，回退到全文检索
            raw_results = do_fulltext_search(params.query, params.top_k)
        else:
            try:
                # 同时执行向量检索和全文检索
                vector_results = await do_vector_search(params.query, params.top_k)
                fulltext_results = do_fulltext_search(params.query, params.top_k)
                
                if params.hybrid_mode == 'weight':
                    # 权重模式：按权重合并结果
                    semantic_weight = params.semantic_weight or 0.7
                    keyword_weight = 1 - semantic_weight
                    
                    # 合并结果，使用文档ID去重
                    merged = {}
                    
                    for r in vector_results:
                        doc_id = r['document_id']
                        merged[doc_id] = {
                            **r,
                            'score': r['score'] * semantic_weight
                        }
                    
                    for r in fulltext_results:
                        doc_id = r['document_id']
                        if doc_id in merged:
                            merged[doc_id]['score'] += r['score'] * keyword_weight
                        else:
                            merged[doc_id] = {
                                **r,
                                'score': r['score'] * keyword_weight
                            }
                    
                    # 按分数排序
                    raw_results = sorted(merged.values(), key=lambda x: x['score'], reverse=True)[:params.top_k]
                    
                else:
                    # Rerank 模式：合并后用 Rerank 模型重排序
                    # 合并去重
                    merged = {}
                    for r in vector_results + fulltext_results:
                        doc_id = r['document_id']
                        if doc_id not in merged or r['score'] > merged[doc_id]['score']:
                            merged[doc_id] = r
                    
                    raw_results = list(merged.values())
                    
                    # 使用 Rerank 重排序
                    if params.enable_rerank and len(raw_results) > 0:
                        try:
                            from app.services.retrieval import RetrievalService
                            retrieval_service = RetrievalService(db)
                            raw_results = await retrieval_service.rerank_results(
                                query=params.query,
                                results=raw_results,
                                top_k=params.top_k
                            )
                        except Exception as e:
                            import logging
                            logging.warning(f"Rerank 失败，使用原始排序: {e}")
                            raw_results = sorted(raw_results, key=lambda x: x['score'], reverse=True)[:params.top_k]
                    else:
                        raw_results = sorted(raw_results, key=lambda x: x['score'], reverse=True)[:params.top_k]
                        
            except Exception as e:
                import logging
                logging.error(f"混合检索失败，回退到全文检索: {e}")
                raw_results = do_fulltext_search(params.query, params.top_k)
    
    else:
        # 向量检索 (默认)
        if not config_data or not config_data.get('enabled', False):
            # 向量检索未启用，回退到全文检索
            raw_results = do_fulltext_search(params.query, params.top_k)
        else:
            try:
                raw_results = await do_vector_search(params.query, params.top_k * 2)
                
                # 如果启用 Rerank
                if params.enable_rerank and len(raw_results) > 0:
                    try:
                        from app.services.retrieval import RetrievalService
                        retrieval_service = RetrievalService(db)
                        raw_results = await retrieval_service.rerank_results(
                            query=params.query,
                            results=raw_results,
                            top_k=params.top_k
                        )
                    except Exception as e:
                        import logging
                        logging.warning(f"Rerank 失败，使用原始排序: {e}")
                
                raw_results = raw_results[:params.top_k]
                
            except Exception as e:
                import logging
                logging.error(f"向量检索失败，回退到全文检索: {e}")
                raw_results = do_fulltext_search(params.query, params.top_k)
    
    # 应用分数阈值过滤
    for idx, r in enumerate(raw_results):
        if actual_threshold > 0 and r['score'] < actual_threshold:
            continue
        
        results.append(RecallResult(
            content=r['content'],
            score=r['score'],
            document_id=r['document_id'],
            document_title=r['document_title'],
            hit_count=r.get('hit_count', 1),
            word_count=r.get('word_count', 0),
            index_position=idx + 1
        ))
    
    elapsed_ms = (time.time() - start_time) * 1000
    
    # 保存历史记录
    history_id = None
    try:
        history = RecallTestHistory(
            knowledge_base_id=kb_id,
            query_text=params.query,
            retrieval_mode=params.retrieval_mode,
            top_k=params.top_k,
            score_threshold=params.score_threshold,
            result_count=len(results),
            elapsed_ms=round(elapsed_ms, 2),
            results=[{
                'content': r.content,
                'score': r.score,
                'document_id': r.document_id,
                'document_title': r.document_title
            } for r in results]
        )
        db.add(history)
        db.commit()
        db.refresh(history)
        history_id = str(history.id)
    except Exception as e:
        import logging
        logging.error(f"保存召回测试历史记录失败: {e}")
        db.rollback()
    
    return RecallTestResponse(
        results=results,
        elapsed_ms=round(elapsed_ms, 2),
        total=len(results),
        history_id=history_id
    )
