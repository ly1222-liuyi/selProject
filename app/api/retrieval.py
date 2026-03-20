"""
检索API路由
提供文档检索和向量检索接口
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from pydantic import BaseModel, Field

from app.database import get_db
from app.services.knowledge_base import KnowledgeBaseService
from app.services.retrieval import RetrievalService
from app.config import settings


router = APIRouter(prefix="/api/retrieval", tags=["retrieval"])


# ============================================================================
# 请求/响应模型
# ============================================================================

class SearchRequest(BaseModel):
    """检索请求"""
    query: str = Field(..., description="查询字符串", min_length=1)
    top_k: int = Field(default=5, description="返回结果数量", ge=1, le=50)
    use_vector: bool = Field(default=True, description="是否使用向量检索")
    use_rerank: bool = Field(default=True, description="是否使用rerank重排序")
    filter_expired: bool = Field(default=True, description="是否过滤过期文档")


class SearchResultItem(BaseModel):
    """检索结果项"""
    title: str = Field(..., description="文档标题")
    url: str = Field(..., description="文档URL")
    snippet: str = Field(..., description="文档摘要")
    score: float = Field(..., description="相关度分数")
    department: Optional[str] = Field(None, description="来源部门")
    publish_date: Optional[str] = Field(None, description="发布日期")
    reranked: bool = Field(default=False, description="是否经过rerank")


class SearchResponse(BaseModel):
    """检索响应"""
    query: str = Field(..., description="查询字符串")
    results: List[SearchResultItem] = Field(..., description="检索结果列表")
    total: int = Field(..., description="结果总数")
    use_vector: bool = Field(..., description="是否使用了向量检索")
    use_rerank: bool = Field(..., description="是否使用了rerank")


class DocumentListItem(BaseModel):
    """文档列表项"""
    id: str = Field(..., description="文档ID")
    title: str = Field(..., description="文档标题")
    source_url: str = Field(..., description="文档URL")
    source_type: str = Field(..., description="来源类型: crawler/web_search")
    source_department: Optional[str] = Field(None, description="来源部门")
    publish_date: Optional[str] = Field(None, description="发布日期")
    crawl_date: str = Field(..., description="爬取日期")
    status: str = Field(..., description="文档状态")


class DocumentListResponse(BaseModel):
    """文档列表响应"""
    documents: List[DocumentListItem] = Field(..., description="文档列表")
    total: int = Field(..., description="文档总数")


class QueryAnalysisResponse(BaseModel):
    """查询分析响应"""
    original_query: str = Field(..., description="原始查询")
    keywords: List[str] = Field(..., description="提取的关键词")
    entities: List[dict] = Field(..., description="识别的实体")
    intent: str = Field(..., description="查询意图")
    department: Optional[str] = Field(None, description="相关部门")


# ============================================================================
# 依赖注入
# ============================================================================

def get_retrieval_service(db: Session = Depends(get_db)) -> RetrievalService:
    """获取检索服务实例"""
    kb_service = KnowledgeBaseService(db)
    return RetrievalService(kb_service)


# ============================================================================
# API端点
# ============================================================================

@router.get("/documents/{document_id}/download")
def download_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    """
    下载文档内容
    
    对于上传的文档，优先返回原始文件；如果原始文件不存在，返回提取的文本内容
    """
    try:
        from uuid import UUID
        from app.models.policy_document import PolicyDocument
        from fastapi.responses import StreamingResponse, FileResponse
        from urllib.parse import quote
        import io
        import os
        
        # 查询文档
        doc = db.query(PolicyDocument).filter(
            PolicyDocument.id == UUID(document_id)
        ).first()
        
        if not doc:
            raise HTTPException(status_code=404, detail="文档不存在")
        
        # 确定文件名
        filename = doc.title
        original_filename = None
        doc_uuid = None
        kb_id = None
        
        if doc.source_url and doc.source_url.startswith("file://"):
            # source_url 格式: file://{kb_id}/{doc_uuid}/{original_filename}
            parts = doc.source_url.replace("file://", "").split("/")
            if len(parts) >= 3:
                kb_id = parts[0]
                doc_uuid = parts[1]
                original_filename = "/".join(parts[2:])  # 处理文件名中可能有 / 的情况
                filename = original_filename
        
        # 尝试返回原始文件
        if kb_id and doc_uuid and original_filename:
            # 获取原始文件扩展名
            file_ext = os.path.splitext(original_filename)[1] if '.' in original_filename else ''
            saved_filename = f"{doc_uuid}{file_ext}"
            saved_path = os.path.join("uploads", kb_id, saved_filename)
            
            if os.path.exists(saved_path):
                # 对文件名进行 URL 编码以支持中文
                encoded_filename = quote(original_filename, safe='')
                
                # 确定 MIME 类型
                mime_types = {
                    '.pdf': 'application/pdf',
                    '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
                    '.doc': 'application/msword',
                    '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                    '.xls': 'application/vnd.ms-excel',
                    '.txt': 'text/plain; charset=utf-8',
                    '.md': 'text/markdown; charset=utf-8',
                    '.html': 'text/html; charset=utf-8',
                    '.htm': 'text/html; charset=utf-8',
                    '.csv': 'text/csv; charset=utf-8',
                }
                mime_type = mime_types.get(file_ext.lower(), 'application/octet-stream')
                
                return FileResponse(
                    path=saved_path,
                    media_type=mime_type,
                    filename=original_filename,
                    headers={
                        "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"
                    }
                )
        
        # 如果原始文件不存在，返回提取的文本内容
        if "." not in filename:
            filename = f"{filename}.txt"
        
        # 创建文件流
        content_bytes = doc.content.encode('utf-8')
        file_stream = io.BytesIO(content_bytes)
        
        # 对文件名进行 URL 编码以支持中文
        encoded_filename = quote(filename, safe='')
        
        # 返回文本文件
        return StreamingResponse(
            file_stream,
            media_type="text/plain; charset=utf-8",
            headers={
                "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}",
                "Content-Length": str(len(content_bytes))
            }
        )
        
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的文档ID")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"下载文档失败: {str(e)}")


@router.get("/documents/{document_id}")
def get_document_detail(
    document_id: str,
    db: Session = Depends(get_db)
):
    """
    获取单个文档的详细信息
    """
    try:
        from uuid import UUID
        from app.models.policy_document import PolicyDocument
        
        # 查询文档
        doc = db.query(PolicyDocument).filter(
            PolicyDocument.id == UUID(document_id)
        ).first()
        
        if not doc:
            raise HTTPException(status_code=404, detail="文档不存在")
        
        # 返回文档详情
        return {
            "id": str(doc.id),
            "title": doc.title,
            "content": doc.content,
            "summary": doc.summary,
            "source_url": doc.source_url,
            "source_type": doc.source_type,
            "source_department": doc.source_department,
            "publish_date": doc.publish_date.isoformat() if doc.publish_date else None,
            "crawl_date": doc.crawl_date.isoformat(),
            "status": doc.status,
            "tags": doc.tags,
            "external_links": getattr(doc, 'external_links', None) or []
        }
        
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的文档ID")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取文档详情失败: {str(e)}")


@router.delete("/documents/{document_id}")
def delete_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    """
    删除单个文档
    """
    try:
        from uuid import UUID
        from app.models.policy_document import PolicyDocument
        from app.services.knowledge_base import KnowledgeBaseService
        from app.models.knowledge_base import KnowledgeBase
        import logging
        
        # 查询文档
        doc = db.query(PolicyDocument).filter(
            PolicyDocument.id == UUID(document_id)
        ).first()
        
        if not doc:
            raise HTTPException(status_code=404, detail="文档不存在")
        
        kb_id = doc.knowledge_base_id
        
        # 使用 KnowledgeBaseService 的删除方法，支持级联删除
        kb_service = KnowledgeBaseService(db)
        kb_service.delete_document(doc.id)
        
        # 同步更新对应的关联知识库计数
        if kb_id:
            # 更新当前被删除文档所在知识库的数量
            kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
            if kb:
                kb.document_count = db.query(PolicyDocument).filter(
                    PolicyDocument.knowledge_base_id == kb_id
                ).count()
                if kb.document_count < 0:
                    kb.document_count = 0
            
            # 级联更新智能默认知识库
            if kb_id == 'default':
                smart_kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == 'smart_default').first()
                if smart_kb:
                    smart_kb.document_count = db.query(PolicyDocument).filter(
                        PolicyDocument.knowledge_base_id == 'smart_default'
                    ).count()
            # 级联更新普通默认知识库
            elif kb_id == 'smart_default':
                default_kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == 'default').first()
                if default_kb:
                    default_kb.document_count = db.query(PolicyDocument).filter(
                        PolicyDocument.knowledge_base_id == 'default'
                    ).count()
                    
        db.commit()
        
        return {"message": "文档删除成功", "id": document_id}
        
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的文档ID")
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"删除文档失败: {str(e)}")


@router.get("/documents", response_model=DocumentListResponse)
def list_documents(
    status: Optional[str] = Query(None, description="文档状态过滤"),
    source_type: Optional[str] = Query(None, description="来源类型过滤: crawler/web_search"),
    department: Optional[str] = Query(None, description="部门过滤"),
    knowledge_base_id: Optional[str] = Query(None, description="知识库ID过滤"),
    limit: int = Query(default=100, description="返回数量限制", ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    获取文档列表
    
    支持按状态、来源类型、部门、知识库ID过滤
    """
    try:
        from app.models.policy_document import PolicyDocument
        
        # 构建查询
        query = db.query(PolicyDocument)
        
        # 应用过滤条件
        if status:
            query = query.filter(PolicyDocument.status == status)
        if source_type:
            query = query.filter(PolicyDocument.source_type == source_type)
        if department:
            query = query.filter(PolicyDocument.source_department == department)
        if knowledge_base_id:
            query = query.filter(PolicyDocument.knowledge_base_id == knowledge_base_id)
        
        # 按爬取日期降序排列
        query = query.order_by(PolicyDocument.crawl_date.desc())
        
        # 应用限制
        query = query.limit(limit)
        
        documents = query.all()
        
        # 格式化结果
        formatted_docs = [
            DocumentListItem(
                id=str(doc.id),
                title=doc.title,
                source_url=doc.source_url,
                source_type=doc.source_type,
                source_department=doc.source_department,
                publish_date=doc.publish_date.isoformat() if doc.publish_date else None,
                crawl_date=doc.crawl_date.isoformat(),
                status=doc.status
            )
            for doc in documents
        ]
        
        return DocumentListResponse(
            documents=formatted_docs,
            total=len(formatted_docs)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"获取文档列表失败: {str(e)}")


@router.post("/search", response_model=SearchResponse)
async def search_documents(
    request: SearchRequest,
    retrieval_service: RetrievalService = Depends(get_retrieval_service)
):
    """
    文档检索接口
    
    支持关键词检索和向量检索（带rerank）
    """
    try:
        # 根据配置选择检索方式
        if request.use_vector and settings.vector_search_enabled:
            # 使用向量检索 + rerank
            results = await retrieval_service.search_with_vector(
                query=request.query,
                top_k=request.top_k,
                use_rerank=request.use_rerank,
                filter_expired=request.filter_expired
            )
            use_vector = True
        else:
            # 使用关键词检索
            results = retrieval_service.search(
                query=request.query,
                top_k=request.top_k,
                use_vector=False,
                filter_expired=request.filter_expired
            )
            use_vector = False
        
        # 格式化结果
        formatted_results = [
            SearchResultItem(
                title=result['title'],
                url=result['url'],
                snippet=result['snippet'],
                score=result['score'],
                department=result.get('department'),
                publish_date=result.get('publish_date').isoformat() if result.get('publish_date') else None,
                reranked=result.get('reranked', False)
            )
            for result in results
        ]
        
        return SearchResponse(
            query=request.query,
            results=formatted_results,
            total=len(formatted_results),
            use_vector=use_vector,
            use_rerank=request.use_rerank and use_vector
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"检索失败: {str(e)}")


@router.get("/analyze", response_model=QueryAnalysisResponse)
def analyze_query(
    query: str = Query(..., description="查询字符串", min_length=1),
    retrieval_service: RetrievalService = Depends(get_retrieval_service)
):
    """
    查询分析接口
    
    分析查询并提取关键词、实体、意图等信息
    """
    try:
        analysis = retrieval_service.analyze_query(query)
        
        return QueryAnalysisResponse(
            original_query=analysis['original_query'],
            keywords=analysis['keywords'],
            entities=analysis['entities'],
            intent=analysis['intent'],
            department=analysis['department']
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询分析失败: {str(e)}")


@router.post("/index-document/{document_id}")
async def index_document(
    document_id: str,
    db: Session = Depends(get_db)
):
    """
    为单个文档生成向量索引
    """
    try:
        from uuid import UUID
        
        kb_service = KnowledgeBaseService(db)
        retrieval_service = RetrievalService(kb_service)
        
        # 获取文档
        doc = kb_service.get_document(UUID(document_id))
        if not doc:
            raise HTTPException(status_code=404, detail="文档不存在")
        
        # 生成向量索引
        success = await retrieval_service.index_document_vector(doc)
        
        if success:
            return {"message": "向量索引生成成功", "document_id": document_id}
        else:
            raise HTTPException(status_code=500, detail="向量索引生成失败")
            
    except ValueError:
        raise HTTPException(status_code=400, detail="无效的文档ID")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"索引失败: {str(e)}")


@router.post("/batch-index")
async def batch_index_documents(
    limit: int = Query(default=100, description="批量处理数量", ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """
    批量为文档生成向量索引
    """
    try:
        kb_service = KnowledgeBaseService(db)
        retrieval_service = RetrievalService(kb_service)
        
        # 获取未索引的文档
        documents = kb_service.list_documents(status='active', limit=limit)
        
        if not documents:
            return {"message": "没有需要索引的文档", "stats": {"success": 0, "failed": 0}}
        
        # 批量生成向量索引
        stats = await retrieval_service.batch_index_documents(documents)
        
        return {
            "message": f"批量索引完成",
            "stats": stats,
            "total_processed": len(documents)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"批量索引失败: {str(e)}")
