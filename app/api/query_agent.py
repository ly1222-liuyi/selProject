"""
Query Agent API路由
提供智能问答接口
"""

from fastapi import APIRouter, Depends, HTTPException, Query as QueryParam
from sqlalchemy.orm import Session
from typing import Optional
from pydantic import BaseModel, Field
from crawl4ai import AsyncWebCrawler

from app.database import get_db
from app.services.knowledge_base import KnowledgeBaseService
from app.services.retrieval import RetrievalService
from app.services.query_agent import QueryAgent
from app.services.llm_client import LLMClient, LLMProvider
from app.services.crawler import CrawlerService
from app.services.crawler import CrawlerService
from app.models.crawler_task import CrawlRule, CrawlerTask
from app.models.security_report import SecurityReport
from app.database import SessionLocal
from app.config import settings
from urllib.parse import urlparse


import logging
import traceback

# 配置日志
logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/query", tags=["query"])


# ============================================================================
# 全局LLM客户端（可选）
# ============================================================================

_llm_client: Optional[LLMClient] = None


async def get_llm_client() -> Optional[LLMClient]:
    """获取LLM客户端实例"""
    global _llm_client
    
    if not settings.llm_enabled:
        return None
    
    if _llm_client is None:
        try:
            provider = LLMProvider(settings.llm_provider)
            _llm_client = LLMClient(provider=provider)
        except Exception as e:
            print(f"警告: LLM客户端初始化失败: {e}")
            return None
    
    return _llm_client


# ============================================================================
# 请求/响应模型
# ============================================================================

class QueryRequest(BaseModel):
    """查询请求"""
    query: str = Field(..., description="用户查询", min_length=1)
    user_id: Optional[str] = Field(None, description="用户ID（可选）")
    source_types: Optional[list[str]] = Field(None, description="信息源类型筛选（可选）: ['crawler', 'web_search']")


class KeywordSearchRequest(BaseModel):
    """关键词搜索请求"""
    query: str = Field(..., description="搜索关键词", min_length=1)
    max_results: Optional[int] = Field(None, description="最大结果数（默认使用系统设置）", ge=1, le=50)
    language: Optional[str] = Field(None, description="搜索语言（默认使用系统设置）: zh, en")


class KeywordSearchResultItem(BaseModel):
    """关键词搜索结果项"""
    title: str = Field(..., description="标题")
    url: str = Field(..., description="URL")
    snippet: str = Field(..., description="摘要")
    score: float = Field(..., description="相关度分数")
    domain: Optional[str] = Field(None, description="域名")


class KeywordSearchResponse(BaseModel):
    """关键词搜索响应"""
    success: bool = Field(..., description="是否成功")
    query: str = Field(..., description="搜索关键词")
    results: list[KeywordSearchResultItem] = Field(..., description="搜索结果列表")
    total: int = Field(..., description="结果总数")
    provider: str = Field(..., description="搜索引擎提供商")
    message: Optional[str] = Field(None, description="消息")


class SaveSearchResultRequest(BaseModel):
    """保存搜索结果请求"""
    title: str = Field(..., description="搜索结果标题")
    url: str = Field(..., description="搜索结果URL")
    snippet: str = Field(..., description="搜索结果摘要")
    domain: Optional[str] = Field(None, description="域名")


class SaveSearchResultResponse(BaseModel):
    """保存搜索结果响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="消息")
    document_id: Optional[str] = Field(None, description="文档ID")
    already_exists: bool = Field(False, description="是否已存在")


class BatchSaveSearchResultsRequest(BaseModel):
    """批量保存搜索结果请求"""
    results: list[SaveSearchResultRequest] = Field(..., description="搜索结果列表")


class BatchSaveSearchResultsResponse(BaseModel):
    """批量保存搜索结果响应"""
    success: bool = Field(..., description="是否成功")
    total: int = Field(..., description="总数")
    saved: int = Field(..., description="保存成功数")
    skipped: int = Field(..., description="跳过数（已存在）")
    failed: int = Field(..., description="失败数")
    errors: list[str] = Field(default_factory=list, description="错误列表")
    document_ids: list[str] = Field(default_factory=list, description="文档ID列表")


class CheckUrlsExistResponse(BaseModel):
    """检查URL是否存在响应"""
    exists: dict[str, bool] = Field(..., description="URL存在性映射")
    document_ids: dict[str, Optional[str]] = Field(..., description="URL到文档ID的映射")


class SourceItem(BaseModel):
    """答案来源"""
    type: str = Field(..., description="来源类型")
    title: str = Field(..., description="来源标题")
    url: str = Field(..., description="来源URL")
    snippet: str = Field(..., description="来源摘要")
    relevance: float = Field(..., description="相关度")


class QueryResponse(BaseModel):
    """查询响应"""
    content: str = Field(..., description="答案内容")
    sources: list[SourceItem] = Field(..., description="信息来源")
    confidence: float = Field(..., description="置信度")
    retrieval_method: str = Field(..., description="检索方法")
    query: str = Field(..., description="原始查询")
    timestamp: str = Field(..., description="时间戳")


class CrawlUrlRequest(BaseModel):
    """URL爬取请求"""
    url: str = Field(..., description="要爬取的URL")
    max_depth: Optional[int] = Field(None, description="最大递归深度（默认使用全局配置）", ge=0, le=10)
    max_pages: Optional[int] = Field(None, description="最大爬取页面数（默认使用全局配置）", ge=0, le=500)
    auto_search: bool = Field(True, description="爬取完成后是否自动检索")
    search_query: Optional[str] = Field(None, description="自动检索的关键词（默认使用URL域名）")


class CrawlUrlResponse(BaseModel):
    """URL爬取响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="消息")
    pages_crawled: int = Field(..., description="爬取的页面数")
    documents_created: int = Field(..., description="创建的文档数")
    documents_updated: int = Field(..., description="更新的文档数")
    documents_skipped: int = Field(0, description="跳过的文档数（内容无变化）")
    errors: list[str] = Field(..., description="错误列表")
    search_results: Optional[QueryResponse] = Field(None, description="自动检索结果（如果启用）")
    task_id: Optional[str] = Field(None, description="爬虫任务ID（用于停止）")
    stopped: bool = Field(False, description="是否被用户停止")


class LinkInfo(BaseModel):
    """链接信息"""
    url: str = Field(..., description="链接URL")
    title: str = Field(..., description="链接标题")
    publish_date: Optional[str] = Field(None, description="发布日期")


class PreviewPageInfo(BaseModel):
    """页面预览信息"""
    url: str = Field(..., description="页面URL")
    title: str = Field(..., description="页面标题")
    content_preview: str = Field(..., description="内容预览（前500字符）")
    content_length: int = Field(..., description="内容总长度")
    links_count: int = Field(..., description="发现的链接数量")


class CrawlPreviewResponse(BaseModel):
    """爬取预览响应"""
    success: bool = Field(..., description="是否成功")
    message: str = Field(..., description="消息")
    main_page: PreviewPageInfo = Field(..., description="主页面信息")
    discovered_links: list[LinkInfo] = Field(..., description="发现的链接列表（结构化）")
    estimated_pages: int = Field(..., description="预计爬取页面数")
    error: Optional[str] = Field(None, description="错误信息")


# ============================================================================
# 依赖注入
# ============================================================================

async def get_query_agent(db: Session = Depends(get_db)) -> QueryAgent:
    """获取Query Agent实例"""
    from app.models.system_config import SystemConfig
    from app.services.web_search import WebSearchService, SearchProvider
    
    kb_service = KnowledgeBaseService(db)
    retrieval_service = RetrievalService(kb_service)
    llm_client = await get_llm_client()
    
    # 从数据库读取搜索引擎配置
    web_search_service = None
    try:
        # 获取搜索设置
        search_config = {}
        config_items = db.query(SystemConfig).filter(SystemConfig.category == 'search').all()
        for item in config_items:
            search_config[item.key] = item.value
        
        # 检查是否启用网络搜索
        search_enabled = search_config.get('enabled', True)
        if search_enabled:
            provider = search_config.get('provider', 'searxng')
            searxng_url = search_config.get('searxng_url', settings.searxng_base_url)
            tavily_key = search_config.get('tavily_key', settings.tavily_api_key)
            
            web_search_service = WebSearchService(
                provider=SearchProvider(provider),
                searxng_base_url=searxng_url,
                tavily_api_key=tavily_key
            )
    except Exception as e:
        print(f"警告: 加载搜索引擎配置失败，使用默认配置: {e}")
        # 使用默认配置
        if settings.web_search_enabled:
            web_search_service = WebSearchService()
    
    return QueryAgent(
        retrieval_service=retrieval_service,
        relevance_threshold=settings.relevance_threshold,
        llm_client=llm_client,
        web_search_service=web_search_service
    )


# ============================================================================
# API端点
# ============================================================================

@router.post("/keyword-search", response_model=KeywordSearchResponse)
async def keyword_search(
    request: KeywordSearchRequest,
    db: Session = Depends(get_db)
):
    """
    关键词搜索接口
    
    直接调用系统设置中的搜索引擎（SearXNG/Tavily）进行网络搜索，
    不查询知识库，直接返回搜索结果。
    
    参数：
    - query: 搜索关键词
    - max_results: 最大结果数（可选，默认使用系统设置）
    - language: 搜索语言（可选，默认使用系统设置）
    """
    from app.models.system_config import SystemConfig
    from app.services.web_search import WebSearchService, SearchProvider
    
    try:
        # 1. 从数据库读取搜索引擎配置
        search_config = {}
        config_items = db.query(SystemConfig).filter(SystemConfig.category == 'search').all()
        for item in config_items:
            search_config[item.key] = item.value
        
        # 检查是否启用网络搜索
        search_enabled = search_config.get('enabled', True)
        if not search_enabled:
            return KeywordSearchResponse(
                success=False,
                query=request.query,
                results=[],
                total=0,
                provider="none",
                message="网络搜索未启用，请在系统设置中启用"
            )
        
        # 获取配置
        provider = search_config.get('provider', 'searxng')
        searxng_url = search_config.get('searxng_url', settings.searxng_base_url)
        tavily_key = search_config.get('tavily_key', settings.tavily_api_key)
        max_results = request.max_results or search_config.get('max_results', 10)
        language = request.language or search_config.get('language', 'zh')
        
        # 2. 创建搜索服务
        web_search_service = WebSearchService(
            provider=SearchProvider(provider),
            searxng_base_url=searxng_url,
            tavily_api_key=tavily_key
        )
        
        # 3. 执行搜索
        results = await web_search_service.search(
            query=request.query,
            max_results=max_results,
            language=language
        )
        
        # 4. 关闭客户端
        await web_search_service.close()
        
        # 5. 转换结果并按score降序排序
        result_items = [
            KeywordSearchResultItem(
                title=r.title,
                url=r.url,
                snippet=r.snippet,
                score=r.score,
                domain=r.domain
            )
            for r in results
        ]
        
        # 按score降序排序（分数高的排前面）
        result_items.sort(key=lambda x: x.score, reverse=True)
        
        return KeywordSearchResponse(
            success=True,
            query=request.query,
            results=result_items,
            total=len(result_items),
            provider=provider,
            message=f"搜索完成，找到 {len(result_items)} 个结果"
        )
        
    except Exception as e:
        import traceback
        error_detail = f"关键词搜索失败: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)
        return KeywordSearchResponse(
            success=False,
            query=request.query,
            results=[],
            total=0,
            provider="unknown",
            message=f"搜索失败: {str(e)}"
        )


@router.post("/save-search-result", response_model=SaveSearchResultResponse)
async def save_search_result(
    request: SaveSearchResultRequest,
    db: Session = Depends(get_db)
):
    """
    保存单个搜索结果到知识库
    
    将搜索结果保存为文档到默认知识库中。
    如果URL已存在，则返回已存在的文档ID。
    
    参数：
    - title: 搜索结果标题
    - url: 搜索结果URL
    - snippet: 搜索结果摘要
    - domain: 域名（可选）
    """
    from app.schemas.policy_document import PolicyDocumentCreate
    
    try:
        kb_service = KnowledgeBaseService(db)
        
        # 1. 检查URL是否已存在
        existing_doc = kb_service.get_document_by_url(request.url)
        if existing_doc:
            return SaveSearchResultResponse(
                success=True,
                message="该URL已存在于知识库中",
                document_id=existing_doc.id,
                already_exists=True
            )
        
        # 2. 创建文档
        doc_create = PolicyDocumentCreate(
            title=request.title,
            content=request.snippet,
            source_url=request.url,
            source_department=request.domain or "网络搜索",
            source_type='web_search',
            knowledge_base_id='default',
            publish_date=None
        )
        
        # 3. 保存到数据库
        doc = kb_service.save_document(doc_create)
        
        return SaveSearchResultResponse(
            success=True,
            message="保存成功",
            document_id=doc.id,
            already_exists=False
        )
        
    except Exception as e:
        import traceback
        error_detail = f"保存搜索结果失败: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)
        raise HTTPException(status_code=500, detail=f"保存失败: {str(e)}")


@router.post("/batch-save-search-results", response_model=BatchSaveSearchResultsResponse)
async def batch_save_search_results(
    request: BatchSaveSearchResultsRequest,
    db: Session = Depends(get_db)
):
    """
    批量保存搜索结果到知识库
    
    将多个搜索结果批量保存为文档到默认知识库中。
    已存在的URL会被跳过。
    
    参数：
    - results: 搜索结果列表
    """
    from app.schemas.policy_document import PolicyDocumentCreate
    
    try:
        kb_service = KnowledgeBaseService(db)
        
        total = len(request.results)
        saved = 0
        skipped = 0
        failed = 0
        errors = []
        document_ids = []
        
        for result in request.results:
            try:
                # 检查URL是否已存在
                existing_doc = kb_service.get_document_by_url(result.url)
                if existing_doc:
                    skipped += 1
                    document_ids.append(existing_doc.id)
                    continue
                
                # 创建并保存文档
                doc_create = PolicyDocumentCreate(
                    title=result.title,
                    content=result.snippet,
                    source_url=result.url,
                    source_department=result.domain or "网络搜索",
                    source_type='web_search',
                    knowledge_base_id='default',
                    publish_date=None
                )
                
                doc = kb_service.save_document(doc_create)
                saved += 1
                document_ids.append(doc.id)
                
            except Exception as e:
                failed += 1
                errors.append(f"{result.url}: {str(e)}")
        
        return BatchSaveSearchResultsResponse(
            success=True,
            total=total,
            saved=saved,
            skipped=skipped,
            failed=failed,
            errors=errors,
            document_ids=document_ids
        )
        
    except Exception as e:
        import traceback
        error_detail = f"批量保存失败: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)
        raise HTTPException(status_code=500, detail=f"批量保存失败: {str(e)}")


@router.get("/check-urls-exist", response_model=CheckUrlsExistResponse)
async def check_urls_exist(
    urls: str = QueryParam(..., description="逗号分隔的URL列表"),
    db: Session = Depends(get_db)
):
    """
    检查URL列表是否已存在于知识库
    
    批量检查多个URL是否已经保存在知识库中。
    
    参数：
    - urls: 逗号分隔的URL列表
    """
    try:
        kb_service = KnowledgeBaseService(db)
        
        # 解析URL列表
        url_list = [url.strip() for url in urls.split(',') if url.strip()]
        
        # 批量检查
        url_to_doc_id = kb_service.check_urls_exist(url_list)
        
        # 构建响应
        exists = {url: (doc_id is not None) for url, doc_id in url_to_doc_id.items()}
        
        return CheckUrlsExistResponse(
            exists=exists,
            document_ids=url_to_doc_id
        )
        
    except Exception as e:
        import traceback
        error_detail = f"检查URL失败: {str(e)}\n{traceback.format_exc()}"
        print(error_detail)
        raise HTTPException(status_code=500, detail=f"检查URL失败: {str(e)}")


@router.post("/answer", response_model=QueryResponse)
async def answer_query(
    request: QueryRequest,
    agent: QueryAgent = Depends(get_query_agent)
):
    """
    智能问答接口
    
    使用多层检索策略回答用户查询：
    1. 知识库检索
    2. 网络搜索（如果知识库无结果）
    3. Playwright自动化（如果网络搜索无结果）
    """
    try:
        # 调用Query Agent
        answer = await agent.answer_query(
            query=request.query,
            user_id=request.user_id,
            source_types=request.source_types
        )
        
        # 格式化响应
        return QueryResponse(
            content=answer.content,
            sources=[
                SourceItem(
                    type=source.type,
                    title=source.title,
                    url=source.url,
                    snippet=source.snippet,
                    relevance=source.relevance
                )
                for source in answer.sources
            ],
            confidence=answer.confidence,
            retrieval_method=answer.retrieval_method.value,
            query=answer.query,
            timestamp=answer.timestamp.isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


@router.get("/format")
async def format_answer(
    query: str = QueryParam(..., description="查询字符串", min_length=1),
    agent: QueryAgent = Depends(get_query_agent)
):
    """
    获取格式化的答案（用于测试）
    
    返回包含来源信息和元数据的完整格式化答案
    """
    try:
        # 调用Query Agent
        answer = await agent.answer_query(query=query)
        
        # 格式化为字符串
        formatted = agent.format_answer(answer)
        
        return {
            "query": query,
            "formatted_answer": formatted,
            "confidence": answer.confidence,
            "retrieval_method": answer.retrieval_method.value
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询失败: {str(e)}")


# ============================================================================
# 异步爬虫任务管理
# ============================================================================

import threading
import uuid

# 全局任务状态存储
_crawl_tasks = {}
_crawl_tasks_lock = threading.Lock()

# 全局安全扫描任务状态存储
_security_tasks = {}
_security_tasks_lock = threading.Lock()


class CrawlTaskStatus:
    """爬虫任务状态"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    STOPPED = "stopped"
    FAILED = "failed"


def _run_crawl_in_thread(task_id: str, url: str, max_depth: Optional[int], max_pages: Optional[int], db_url: str):
    """在后台线程中执行爬虫任务"""
    import logging
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.services.simple_crawler import SimpleCrawlerService
    from app.services.knowledge_base import KnowledgeBaseService
    from app.models.crawler_task import CrawlerTask
    from app.models.crawler_config import CrawlerConfig, DEFAULT_CRAWLER_CONFIG
    from urllib.parse import urlparse
    
    logger = logging.getLogger(__name__)
    logger.info(f"后台线程开始执行爬虫任务: {task_id}")
    
    try:
        # 更新状态为运行中
        with _crawl_tasks_lock:
            if task_id in _crawl_tasks:
                _crawl_tasks[task_id]['status'] = CrawlTaskStatus.RUNNING
        
        # 检查是否是 MediaCrawler 任务
        if url.startswith('media:'):
            keyword = url[6:].strip()
            logger.info(f"检测到MediaCrawler任务: {keyword}")
            
            try:
                # 创建数据库连接
                engine = create_engine(db_url)
                SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
                db = SessionLocal()
                
                try:
                    from app.services.media_crawler import MediaCrawlerService
                    from app.services.xhs_login import check_login_state
                    from app.services.knowledge_base import KnowledgeBaseService
                    from app.schemas.policy_document import PolicyDocumentCreate
                    import asyncio
                    
                    # 定义进度回调
                    def update_progress(msg: str):
                        with _crawl_tasks_lock:
                            if task_id in _crawl_tasks:
                                _crawl_tasks[task_id]['current_url'] = msg
                                logger.info(f"MediaCrawler进度[{task_id}]: {msg}")
                    
                    update_progress("检查登录状态...")
                    
                    # 检查登录状态
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    
                    is_logged_in = loop.run_until_complete(check_login_state("xhs"))
                    
                    if not is_logged_in:
                        raise Exception("小红书未登录，请先扫码登录 (访问 /api/media-crawler/login)")
                    
                    update_progress(f"正在搜索: {keyword}")
                    
                    # 初始化服务并搜索
                    media_service = MediaCrawlerService()
                    kb_service = KnowledgeBaseService(db)
                    
                    # 执行异步搜索 - 增加到 100 条结果（最多 5 页）
                    results = loop.run_until_complete(
                        media_service.search(keyword, platforms=["xhs"], max_per_platform=100, progress_callback=update_progress)
                    )
                    
                    loop.run_until_complete(media_service.close())
                    loop.close()
                    
                    if not results:
                        raise Exception("未找到相关内容，请尝试其他关键词")
                    
                    update_progress(f"找到 {len(results)} 条结果，正在保存...")
                    
                    # 初始化实时统计
                    live_stats = {
                        'success': True,
                        'pages_crawled': len(results),
                        'documents_created': 0,
                        'documents_updated': 0,
                        'documents_skipped': 0,
                        'errors': [],
                        'stopped': False
                    }
                    
                    # 立即更新一次状态，让前端知道总数
                    with _crawl_tasks_lock:
                        if task_id in _crawl_tasks:
                            _crawl_tasks[task_id]['result'] = live_stats.copy()

                    # 保存每条结果到知识库
                    docs_created = 0
                    docs_updated = 0
                    docs_failed = 0
                    
                    for i, item in enumerate(results):
                        try:
                            # 确保内容不为空 - 使用标题作为兜底
                            final_content = item.content or item.title or "无内容"
                            logger.info(f"处理文档 {i+1}/{len(results)}: title='{item.title[:30] if item.title else 'N/A'}', url='{item.url[:50] if item.url else 'N/A'}', content_len={len(final_content)}, images={len(item.images) if item.images else 0}")
                            
                            # 准备元数据，包含图片信息
                            metadata = {}
                            if item.images:
                                metadata['images'] = item.images
                                logger.info(f"保存 {len(item.images)} 张图片到 metadata")
                            if item.stats:
                                metadata['stats'] = item.stats
                            
                            doc_create = PolicyDocumentCreate(
                                title=item.title or "无标题",
                                content=final_content,
                                source_url=item.url or f"media://xhs/{item.note_id}",
                                source_department=f"小红书-{item.author}",
                                source_type='media_crawler',
                                publish_date=None,
                                knowledge_base_id='default',
                                metadata=metadata if metadata else None
                            )
                            
                            # 检查是否存在
                            existing_doc = kb_service.get_document_by_url(item.url) if item.url else None
                            
                            if existing_doc:
                                from app.schemas.policy_document import PolicyDocumentUpdate
                                # 更新时也保存图片信息
                                update_metadata = {}
                                if item.images:
                                    update_metadata['images'] = item.images
                                if item.stats:
                                    update_metadata['stats'] = item.stats
                                
                                kb_service.update_document(
                                    existing_doc.id, 
                                    PolicyDocumentUpdate(
                                        content=final_content, 
                                        title=item.title,
                                        metadata=update_metadata if update_metadata else None
                                    )
                                )
                                docs_updated += 1
                                live_stats['documents_updated'] = docs_updated
                            else:
                                kb_service.save_document(doc_create)
                                docs_created += 1
                                live_stats['documents_created'] = docs_created
                                
                            update_progress(f"已处理 {i+1}/{len(results)} 条结果")
                            
                            # 每处理5条更新一次前端统计
                            if i % 5 == 0 or i == len(results) - 1:
                                with _crawl_tasks_lock:
                                    if task_id in _crawl_tasks:
                                        _crawl_tasks[task_id]['result'] = live_stats.copy()
                            
                        except Exception as e:
                            docs_failed += 1
                            live_stats['documents_skipped'] = docs_failed
                            logger.error(f"保存文档失败 [{i+1}/{len(results)}]: {e}")
                            
                    logger.info(f"保存统计: 创建={docs_created}, 更新={docs_updated}, 失败={docs_failed}")
                    
                    # 更新最终任务状态
                    result = live_stats
                    
                    with _crawl_tasks_lock:
                        if task_id in _crawl_tasks:
                            _crawl_tasks[task_id]['status'] = CrawlTaskStatus.COMPLETED
                            _crawl_tasks[task_id]['result'] = result
                            
                    logger.info(f"MediaCrawler任务完成: {task_id}, 结果: {result}")
                    return
                    
                finally:
                    db.close()
                    engine.dispose()
                    
            except Exception as e:
                logger.error(f"MediaCrawler任务失败: {e}")
                with _crawl_tasks_lock:
                    if task_id in _crawl_tasks:
                        _crawl_tasks[task_id]['status'] = CrawlTaskStatus.FAILED
                        _crawl_tasks[task_id]['error'] = str(e)
                return

        # 创建新的数据库连接（线程安全）
        engine = create_engine(db_url)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        try:
            # 读取全局配置
            global_config = DEFAULT_CRAWLER_CONFIG.copy()
            config_items = db.query(CrawlerConfig).all()
            for item in config_items:
                if item.key in global_config:
                    global_config[item.key] = item.value
            
            # 使用全局配置作为默认值
            effective_max_depth = max_depth if max_depth is not None else global_config.get('default_max_depth', 3)
            effective_max_pages = max_pages if max_pages is not None else global_config.get('default_max_pages', 50)
            effective_crawl_mode = global_config.get('default_crawl_mode', 'recursive')
            effective_request_interval = global_config.get('default_request_interval', 1000)
            effective_url_exclude_patterns = global_config.get('default_url_exclude_patterns', [])
            
            logger.info(f"使用配置: max_depth={effective_max_depth}, max_pages={effective_max_pages}, "
                       f"crawl_mode={effective_crawl_mode}, request_interval={effective_request_interval}ms")
            
            # 创建知识库服务
            kb_service = KnowledgeBaseService(db)
            
            # 解析URL
            parsed_url = urlparse(url)
            
            # 创建临时爬虫任务（使用全局配置）
            temp_task = CrawlerTask(
                name=f"即时爬取-{parsed_url.netloc}",
                target_url=url,
                schedule="",
                crawl_mode=effective_crawl_mode,
                max_depth=effective_max_depth,
                max_pages=effective_max_pages,
                request_interval=effective_request_interval,
                url_exclude_patterns=effective_url_exclude_patterns,
                crawl_rules=[
                    {
                        "selector": "body",
                        "extract_fields": ["text"],
                        "follow_links": True,
                        "max_depth": effective_max_depth
                    }
                ],
                status="active"
            )
            
            # 执行爬取
            crawler = SimpleCrawlerService(kb_service, task_id=task_id)
            result = crawler.execute_crawl_task(
                task=temp_task,
                max_pages=effective_max_pages
            )
            
            # 更新任务状态
            with _crawl_tasks_lock:
                if task_id in _crawl_tasks:
                    if result.get('stopped', False):
                        _crawl_tasks[task_id]['status'] = CrawlTaskStatus.STOPPED
                    else:
                        _crawl_tasks[task_id]['status'] = CrawlTaskStatus.COMPLETED
                    _crawl_tasks[task_id]['result'] = result
            
            logger.info(f"爬虫任务完成: {task_id}, 结果: {result}")
            
        finally:
            db.close()
            engine.dispose()
            
    except Exception as e:
        logger.error(f"爬虫任务失败: {task_id}, 错误: {e}")
        with _crawl_tasks_lock:
            if task_id in _crawl_tasks:
                _crawl_tasks[task_id]['status'] = CrawlTaskStatus.FAILED
                _crawl_tasks[task_id]['error'] = str(e)


@router.post("/crawl-url", response_model=CrawlUrlResponse)
async def crawl_url(
    request: CrawlUrlRequest,
    db: Session = Depends(get_db),
    agent: QueryAgent = Depends(get_query_agent)
):
    """
    即时爬取URL接口（异步执行）
    
    功能：
    1. 验证URL格式
    2. 启动后台线程执行爬取
    3. 立即返回task_id
    4. 前端通过轮询获取状态
    
    参数：
    - url: 要爬取的URL
    - max_depth: 最大递归深度（默认3层）
    - max_pages: 最大爬取页面数（默认50页）
    - auto_search: 是否自动检索（默认True）
    - search_query: 检索关键词（默认使用域名）
    """
    import logging
    import sys
    
    logger = logging.getLogger(__name__)
    
    try:
        logger.info(f"收到爬取请求: {request.url}")
        
        # 1. 验证URL格式
        parsed_url = urlparse(request.url)
        
        # 特别处理 media: 前缀
        if request.url.startswith('media:'):
            # MediaCrawler 模式下，media: 后可以是URL也可以是关键词
            # 只要不为空即可
            content = request.url[6:].strip()
            if not content:
                raise HTTPException(
                    status_code=400,
                    detail="MediaCrawler查询内容不能为空"
                )
            logger.info(f"MediaCrawler查询验证通过: {content}")
        elif not parsed_url.scheme or not parsed_url.netloc:
            raise HTTPException(
                status_code=400,
                detail="无效的URL格式，请输入完整的URL（包含http://或https://）"
            )
        
        logger.info(f"URL验证通过: {parsed_url.netloc}")
        
        # 2. 生成任务ID
        task_id = f"crawl_{uuid.uuid4().hex[:8]}"
        
        # 3. 初始化任务状态
        with _crawl_tasks_lock:
            _crawl_tasks[task_id] = {
                'status': CrawlTaskStatus.PENDING,
                'url': request.url,
                'result': None,
                'error': None,
                'stop_requested': False
            }
        
        # 4. 在后台线程中执行爬取
        if sys.platform == 'win32':
            logger.info(f"检测到Windows系统，启动后台线程执行爬虫: {task_id}")
            
            # 获取数据库URL
            from app.config import settings
            db_url = settings.database_url
            
            # 启动后台线程
            thread = threading.Thread(
                target=_run_crawl_in_thread,
                args=(task_id, request.url, request.max_depth, request.max_pages, db_url),
                daemon=True
            )
            thread.start()
            
            # 立即返回，不等待爬取完成
            return CrawlUrlResponse(
                success=True,
                message=f"爬虫任务已启动，任务ID: {task_id}",
                pages_crawled=0,
                documents_created=0,
                documents_updated=0,
                errors=[],
                search_results=None,
                task_id=task_id,
                stopped=False
            )
        else:
            # Linux/Mac: 使用Crawl4AI（保持原有逻辑）
            logger.info("使用Crawl4AI爬虫")
            
            from app.models.crawler_task import CrawlerTask
            
            temp_task = CrawlerTask(
                name=f"即时爬取-{parsed_url.netloc}",
                target_url=request.url,
                schedule="",
                crawl_rules=[
                    {
                        "selector": "body",
                        "extract_fields": ["text"],
                        "follow_links": True,
                        "max_depth": request.max_depth
                    }
                ],
                status="active"
            )
            
            kb_service = KnowledgeBaseService(db)
            crawler = CrawlerService(kb_service)
            
            try:
                crawler.crawler = AsyncWebCrawler(verbose=True)
                await crawler.crawler.__aenter__()
                
                crawl_result = await crawler.execute_crawl_task(
                    task=temp_task,
                    max_pages=request.max_pages
                )
            finally:
                if crawler.crawler:
                    await crawler.crawler.__aexit__(None, None, None)
            
            return CrawlUrlResponse(
                success=crawl_result['success'],
                message=f"成功爬取 {crawl_result['pages_crawled']} 个页面",
                pages_crawled=crawl_result['pages_crawled'],
                documents_created=crawl_result['documents_created'],
                documents_updated=crawl_result['documents_updated'],
                errors=crawl_result['errors'],
                search_results=None,
                task_id=task_id,
                stopped=False
            )
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = f"爬取失败: {str(e)}\n{traceback.format_exc()}"
        logger.error(error_detail)
        raise HTTPException(status_code=500, detail=f"爬取失败: {str(e) or '未知错误，请查看后端日志'}")


@router.post("/preview-url", response_model=CrawlPreviewResponse)
async def preview_url(
    url: str = QueryParam(..., description="要预览的URL"),
    max_depth: int = QueryParam(1, description="最大递归深度", ge=1, le=10)
):
    """
    预览URL爬取信息（使用增强多策略爬虫）
    
    功能：
    1. 使用多种爬虫策略（requests、Crawl4AI、Playwright）爬取主页面
    2. 自动选择最佳策略以获取最多链接
    3. 提取标题、内容预览、所有链接
    4. 返回预览信息供用户确认
    5. 不存入知识库
    
    参数：
    - url: 要预览的URL
    - max_depth: 最大递归深度（用于估算页面数）
    """
    import logging
    
    logger = logging.getLogger(__name__)
    
    try:
        logger.info(f"收到预览请求（增强爬虫）: {url}")
        
        # 1. 验证URL格式
        parsed_url = urlparse(url)
        if not parsed_url.scheme or not parsed_url.netloc:
            raise HTTPException(
                status_code=400,
                detail="无效的URL格式，请输入完整的URL（包含http://或https://）"
            )
        
        # 2. 使用增强爬虫服务预览URL
        from app.services.enhanced_crawler import EnhancedCrawlerService
        
        enhanced_crawler = EnhancedCrawlerService(min_links_threshold=5)
        preview_result = await enhanced_crawler.preview_url(url)
        
        if not preview_result.success:
            return CrawlPreviewResponse(
                success=False,
                message=f"预览失败: {preview_result.error}",
                main_page=PreviewPageInfo(
                    url=url,
                    title="",
                    content_preview="",
                    content_length=0,
                    links_count=0
                ),
                discovered_links=[],
                estimated_pages=0,
                error=preview_result.error
            )
        
        # 3. 准备预览响应
        # 转换链接信息格式
        link_infos = [
            LinkInfo(
                url=link.url,
                title=link.title,
                publish_date=link.publish_date
            )
            for link in preview_result.links
        ]
        
        # 估算页面数（基于链接数和深度）
        estimated_pages = len(link_infos) * max_depth
        
        # 构建消息，包含策略信息
        strategy_info = f"使用策略: {preview_result.strategy_used}"
        if preview_result.link_counts:
            counts_info = ", ".join([f"{k}: {v}个链接" for k, v in preview_result.link_counts.items()])
            strategy_info += f" ({counts_info})"
        
        logger.info(f"预览成功: {url}, {strategy_info}, 总链接数: {preview_result.total_links}")
        
        return CrawlPreviewResponse(
            success=True,
            message=f"预览成功 - {strategy_info}",
            main_page=PreviewPageInfo(
                url=url,
                title=preview_result.title,
                content_preview=preview_result.content_preview,
                content_length=preview_result.content_length,
                links_count=preview_result.total_links
            ),
            discovered_links=link_infos,
            estimated_pages=estimated_pages
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"预览失败: {e}")
        raise HTTPException(status_code=500, detail=f"预览失败: {str(e)}")


@router.post("/stop-crawl")
async def stop_crawl(
    task_id: str = QueryParam(..., description="要停止的爬虫任务ID")
):
    """
    停止正在进行的爬虫任务
    
    参数：
    - task_id: 爬虫任务ID
    """
    import logging
    logger = logging.getLogger(__name__)
    
    try:
        from app.services.simple_crawler import SimpleCrawlerService
        
        # 停止指定任务
        SimpleCrawlerService.stop_task(task_id)
        
        # 更新任务状态
        with _crawl_tasks_lock:
            if task_id in _crawl_tasks:
                _crawl_tasks[task_id]['stop_requested'] = True
                if _crawl_tasks[task_id]['status'] == CrawlTaskStatus.PENDING:
                    _crawl_tasks[task_id]['status'] = CrawlTaskStatus.STOPPED
        
        logger.info(f"已发送停止信号给爬虫任务: {task_id}")
        
        return {
            "success": True,
            "message": f"已停止爬虫任务: {task_id}"
        }
        
    except Exception as e:
        logger.error(f"停止爬虫失败: {e}")
        raise HTTPException(status_code=500, detail=f"停止爬虫失败: {str(e)}")


class CrawlStatusResponse(BaseModel):
    """爬虫任务状态响应"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态: pending, running, completed, stopped, failed")
    url: Optional[str] = Field(None, description="爬取的URL")
    pages_crawled: int = Field(0, description="已爬取页面数")
    documents_created: int = Field(0, description="创建的文档数")
    documents_updated: int = Field(0, description="更新的文档数")
    documents_skipped: int = Field(0, description="跳过的文档数（内容无变化）")
    errors: list[str] = Field(default_factory=list, description="错误列表")
    stopped: bool = Field(False, description="是否被用户停止")
    error_message: Optional[str] = Field(None, description="错误信息")
    current_url: Optional[str] = Field(None, description="当前正在爬取的URL")


@router.get("/crawl-status", response_model=CrawlStatusResponse)
async def get_crawl_status(
    task_id: str = QueryParam(..., description="爬虫任务ID")
):
    """
    获取爬虫任务状态
    
    参数：
    - task_id: 爬虫任务ID
    
    返回：
    - 任务状态信息
    """
    import logging
    from app.services.simple_crawler import SimpleCrawlerService
    
    logger = logging.getLogger(__name__)
    
    try:
        with _crawl_tasks_lock:
            if task_id not in _crawl_tasks:
                raise HTTPException(status_code=404, detail=f"任务不存在: {task_id}")
            
            task_info = _crawl_tasks[task_id]
            result = task_info.get('result', {}) or {}
            
            # 如果任务仍在执行或刚收到停止请求，优先返回实时进度
            if task_info['status'] == CrawlTaskStatus.RUNNING or (
                task_info.get('stop_requested') and task_info['status'] == CrawlTaskStatus.STOPPED and not result
            ):
                progress = SimpleCrawlerService.get_progress(task_id)
                current_url_status = task_info.get('current_url')
                
                if progress:
                    # 如果有SimpleCrawler进度，优先使用，但如果没有current_url则使用task_info的
                    return CrawlStatusResponse(
                        task_id=task_id,
                        status=task_info['status'],
                        url=task_info.get('url'),
                        pages_crawled=progress.get('pages_crawled', 0),
                        documents_created=progress.get('documents_created', 0),
                        documents_updated=progress.get('documents_updated', 0),
                        documents_skipped=progress.get('documents_skipped', 0),
                        errors=[],
                        stopped=task_info.get('stop_requested', False),
                        error_message=None,
                        current_url=progress.get('current_url') or current_url_status
                    )
                elif current_url_status:
                     # 只有 MediaCrawler 会在这里且 progress 为 None
                     return CrawlStatusResponse(
                        task_id=task_id,
                        status=task_info['status'],
                        url=task_info.get('url'),
                        pages_crawled=0,
                        documents_created=0,
                        documents_updated=0,
                        documents_skipped=0,
                        errors=[],
                        stopped=False,
                        error_message=None,
                        current_url=current_url_status
                    )
            
            # 这里的 errors 列表可能为空，甚至如果任务失败，result 可能是 None
            errors_list = result.get('errors', []) if result else []
            if task_info.get('error'):
                errors_list.append(task_info.get('error'))

            return CrawlStatusResponse(
                task_id=task_id,
                status=task_info['status'],
                url=task_info.get('url'),
                pages_crawled=result.get('pages_crawled', 0),
                documents_created=result.get('documents_created', 0),
                documents_updated=result.get('documents_updated', 0),
                documents_skipped=result.get('documents_skipped', 0),
                errors=errors_list,
                stopped=result.get('stopped', False) or task_info['status'] == CrawlTaskStatus.STOPPED,
                error_message=task_info.get('error'),
                current_url=None
            )
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"获取爬虫状态失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取状态失败: {str(e)}")


# ============================================================================
# 安全信息检索 API
# ============================================================================

class SecurityScanRequest(BaseModel):
    """安全扫描请求"""
    domain: str = Field(..., description="要扫描的域名", min_length=1)
    max_pages: Optional[int] = Field(500, description="最大扫描页面数，0表示无限制", ge=0)
    check_external_links: Optional[bool] = Field(True, description="是否检查外链")
    check_sensitive_info: Optional[bool] = Field(True, description="是否检查敏感信息")
    check_illegal_content: Optional[bool] = Field(True, description="是否检查非法内容")
    check_errors: Optional[bool] = Field(True, description="是否检查错误信息")
    include_subdomains: Optional[bool] = Field(False, description="是否包含子域名扫描")
    enhanced_mode: Optional[bool] = Field(False, description="是否开启增强模式（抗反爬）")


class SecurityIssueItem(BaseModel):
    """安全问题项"""
    issue_type: str = Field(..., description="问题类型")
    severity: str = Field(..., description="严重程度: critical, high, medium, low, info")
    title: str = Field(..., description="问题标题")
    description: str = Field(..., description="问题描述")
    url: str = Field(..., description="问题URL")
    evidence: Optional[str] = Field(None, description="证据")
    recommendation: Optional[str] = Field(None, description="修复建议")
    detected_at: str = Field(..., description="检测时间")


class ExternalLinkItem(BaseModel):
    """外链项"""
    url: str = Field(..., description="外链URL")
    domain: str = Field(..., description="外链域名")
    found_on: str = Field(..., description="发现页面")
    suspicious: bool = Field(False, description="是否可疑")
    reason: Optional[str] = Field(None, description="可疑原因")
    crawled: Optional[bool] = Field(False, description="是否已爬取")


class SecurityScanResponse(BaseModel):
    """安全扫描初始响应"""
    success: bool = Field(..., description="是否成功启动")
    message: str = Field(..., description="消息")
    task_id: str = Field(..., description="扫描任务ID")
    status: str = Field(..., description="任务状态")


class SecurityScanStatusResponse(BaseModel):
    """安全扫描状态响应"""
    task_id: str = Field(..., description="任务ID")
    status: str = Field(..., description="任务状态: pending, running, completed, failed")
    target_domain: str = Field(..., description="目标域名")
    pages_scanned: int = Field(0, description="扫描页面数")
    issues_count: int = Field(0, description="发现的问题数")
    external_links_count: int = Field(0, description="发现的外链数")
    current_url: Optional[str] = Field(None, description="当前扫描的URL")
    scan_start: Optional[str] = Field(None, description="开始时间")
    scan_end: Optional[str] = Field(None, description="结束时间")
    result: Optional[dict] = Field(None, description="最终结果（仅在完成后返回）")
    error: Optional[str] = Field(None, description="错误信息")
    latest_issues: Optional[list] = Field(None, description="最新发现的问题")
    latest_external_links: Optional[list] = Field(None, description="最新发现的外链")
    scanned_pages_list: Optional[list] = Field(None, description="已扫描的页面列表")


async def _run_security_scan_task(task_id: str, request: SecurityScanRequest):
    """执行安全扫描任务"""
    import logging
    # Move imports later to avoid blocking status update
    # from app.services.security_scanner import SecurityScanner
    import traceback
    from datetime import datetime
    
    logger = logging.getLogger(__name__)
    logger.info(f"DEBUG: _run_security_scan_task started for {task_id}")
    
    try:
        # 更新状态为运行中
        with _security_tasks_lock:
            if task_id in _security_tasks:
                _security_tasks[task_id]['status'] = 'running'
                _security_tasks[task_id]['scan_start'] = datetime.now().isoformat()
                logger.info(f"DEBUG: Task {task_id} status updated to running")

        # Import here
        try:
            logger.info("DEBUG: Importing SecurityScanner...")
            from app.services.security_scanner import SecurityScanner
            logger.info("DEBUG: SecurityScanner imported")
        except Exception as e:
            logger.error(f"Failed to import SecurityScanner: {e}")
            raise
        
        # 定义进度回调
        async def progress_callback(progress_data):
            with _security_tasks_lock:
                if task_id in _security_tasks:
                    task = _security_tasks[task_id]
                    # 更新进度信息
                    task['pages_scanned'] = progress_data.get('pages_scanned', 0)
                    task['current_url'] = progress_data.get('current_url')
                    if 'issues_count' in progress_data:
                        task['issues_count'] = progress_data['issues_count']
                    if 'external_links_count' in progress_data:
                        task['external_links_count'] = progress_data['external_links_count']
                    if 'latest_issues' in progress_data:
                        task['latest_issues'] = progress_data['latest_issues']
                    if 'latest_external_links' in progress_data:
                        task['latest_external_links'] = progress_data['latest_external_links']
                    if 'current_url' in progress_data and progress_data['current_url']:
                        if 'scanned_pages_list' not in task:
                            task['scanned_pages_list'] = []
                        if progress_data['current_url'] not in task['scanned_pages_list']:
                             task['scanned_pages_list'].append(progress_data['current_url'])
        
        # 定义停止检查函数
        def should_stop():
            with _security_tasks_lock:
                if task_id in _security_tasks:
                    return _security_tasks[task_id].get('stop_requested', False)
            return False
        
        # 清理域名
        domain = request.domain.strip()
        if domain.startswith('http://'):
            domain = domain[7:]
        elif domain.startswith('https://'):
            domain = domain[8:]
        if domain.endswith('/'):
            domain = domain[:-1]
        
        # logger.info(f"后台任务开始安全扫描: {domain}, task_id: {task_id}")
        
        from app.database import SessionLocal
    
        db = SessionLocal()
        try:
            async with SecurityScanner() as scanner:
                result = await scanner.scan_site(
                    domain=domain,
                    max_pages=request.max_pages,
                    check_external_links=request.check_external_links,
                    check_sensitive_info=request.check_sensitive_info,
                    check_illegal_content=request.check_illegal_content,
                    check_errors=request.check_errors,
                    include_subdomains=request.include_subdomains,
                    enhanced_mode=request.enhanced_mode,
                    db=db,
                    progress_callback=progress_callback,
                    should_stop=should_stop
                )
        finally:
            db.close()
        
        # 转换结果
        result_dict = result.to_dict()
        
        # 更新任务状态为完成
        with _security_tasks_lock:
            if task_id in _security_tasks:
                task = _security_tasks[task_id]
                task['status'] = 'completed'
                task['scan_end'] = datetime.now().isoformat()
                task['result'] = result_dict
                task['pages_scanned'] = result_dict['pages_scanned']
                task['issues_count'] = len(result_dict['issues'])
                task['external_links_count'] = len(result_dict['external_links'])
                task['current_url'] = None
            
            # 自动保存逻辑已移除，改为前端手动存档
            # try:
            #     db = SessionLocal()
            #     report = SecurityReport(
            #         domain=task['target_domain'],
            #         task_id=task_id,
            #         status='completed',
            #         start_time=datetime.fromisoformat(task['scan_start']),
            #         end_time=datetime.now(),
            #         pages_scanned=result_dict['pages_scanned'],
            #         issues_count=len(result_dict['issues']),
            #         external_links_count=len(result_dict['external_links']),
            #         issues=result_dict['issues'],
            #         external_links=result_dict['external_links'],
            #         issues_summary=result_dict.get('issues_summary')
            #     )
            #     db.add(report)
            #     db.commit()
            #     db.close()
            #     logger.info(f"安全扫描报告已保存到数据库: {task['target_domain']}")
            # except Exception as db_e:
            #     logger.error(f"保存安全扫描报告失败: {db_e}")
            #     logger.error(traceback.format_exc())

        
        logger.info(f"安全扫描任务完成: {task_id}")
        
    except Exception as e:
        error_msg = f"安全扫描任务失败: {str(e)}"
        logger.error(error_msg)
        logger.error(traceback.format_exc())
        
        with _security_tasks_lock:
            if task_id in _security_tasks:
                _security_tasks[task_id]['status'] = 'failed'
                _security_tasks[task_id]['error'] = error_msg


@router.post("/security-scan", response_model=SecurityScanResponse)
async def security_scan(
    request: SecurityScanRequest
):
    """
    执行安全扫描
    触发后台扫描任务
    """
    logger.info(f"DEBUG: Received security-scan request for {request.domain}")
    import uuid
    import asyncio
    
    # 生成任务ID
    task_id = f"sec_{uuid.uuid4().hex[:8]}"
    
    # 初始化任务状态
    with _security_tasks_lock:
        _security_tasks[task_id] = {
            'task_id': task_id,
            'status': 'pending',
            'target_domain': request.domain,
            'pages_scanned': 0,
            'issues_count': 0,
            'external_links_count': 0,
            'current_url': None,
            'scan_start': None,
            'scan_end': None,
            'result': None,
            'error': None,
            'latest_issues': [],
            'latest_external_links': [],
            'stop_requested': False
        }
    
    # 启动后台任务
    asyncio.create_task(_run_security_scan_task(task_id, request))
    
    return SecurityScanResponse(
        success=True,
        message="安全扫描任务已启动",
        task_id=task_id,
        status="pending"
    )


@router.post("/security-scan/stop")
async def stop_security_scan(
    task_id: str = QueryParam(..., description="任务ID")
):
    """停止安全扫描任务"""
    with _security_tasks_lock:
        if task_id not in _security_tasks:
            raise HTTPException(status_code=404, detail=f"任务不存在: {task_id}")
        
        _security_tasks[task_id]['stop_requested'] = True
        _security_tasks[task_id]['status'] = 'stopping'
    
    return {"success": True, "message": "已发送停止请求"}


@router.get("/security-scan/status", response_model=SecurityScanStatusResponse)
async def get_security_scan_status(
    task_id: str = QueryParam(..., description="任务ID"),
    db: Session = Depends(get_db)
):
    """获取安全扫描任务状态"""
    # 1. 优先检查内存中的实时任务状态 (Ad-hoc tasks)
    with _security_tasks_lock:
        if task_id in _security_tasks:
            task = _security_tasks[task_id]
            return SecurityScanStatusResponse(
                task_id=task['task_id'],
                status=task['status'],
                target_domain=task['target_domain'],
                pages_scanned=task['pages_scanned'],
                issues_count=task['issues_count'],
                external_links_count=task['external_links_count'],
                current_url=task['current_url'],
                scan_start=task['scan_start'],
                scan_end=task['scan_end'],
                result=task['result'],
                error=task['error'],
                latest_issues=task.get('latest_issues', []),
                latest_external_links=task.get('latest_external_links', []),
                scanned_pages_list=task.get('scanned_pages_list', [])
            )
            
    # 2. 如果内存中没有，检查数据库 (Persistent tasks)
    # 检查 CrawlerTask
    task = db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
    if not task:
        raise HTTPException(status_code=404, detail=f"任务不存在: {task_id}")
    
    # 检查最新的 SecurityReport
    report = db.query(SecurityReport).filter(SecurityReport.task_id == str(task.id)).order_by(SecurityReport.created_at.desc()).first()
    
    # 构造响应
    if report:
        # 提取已扫描页面URL列表
        scanned_urls = []
        if report.scanned_pages:
             # report.scanned_pages 是 List[Dict] or List[str]
            if isinstance(report.scanned_pages, list):
                for page in report.scanned_pages:
                    if isinstance(page, dict) and 'url' in page:
                         scanned_urls.append(page['url'])
                    elif isinstance(page, str):
                         scanned_urls.append(page)
                         
        return SecurityScanStatusResponse(
            task_id=str(task.id),
            status=report.status, # 使用报告的状态
            target_domain=report.domain,
            pages_scanned=report.pages_scanned,
            issues_count=report.issues_count,
            external_links_count=report.external_links_count,
            current_url=None, # DB任务暂无实时当前URL
            scan_start=report.start_time.isoformat() if report.start_time else None,
            scan_end=report.end_time.isoformat() if report.end_time else None,
            result={ # 构造简化的 result 对象
                'issues': report.issues,
                'external_links': report.external_links,
                'issues_summary': report.issues_summary
            },
            error=None,
            latest_issues=[], # 历史记录无实时流
            latest_external_links=[],
            scanned_pages_list=scanned_urls
        )
    else:
        # 任务存在但无报告（可能是正在运行，或者刚创建）
        return SecurityScanStatusResponse(
            task_id=str(task.id),
            status=task.status,
            target_domain=task.target_url or "",
            pages_scanned=0,
            issues_count=0,
            external_links_count=0,
            current_url=None,
            scan_start=task.last_run_time.isoformat() if task.last_run_time else None,
            scan_end=None,
            result=None,
            error=None, 
            latest_issues=[],
            latest_external_links=[],
            scanned_pages_list=[]
        )

# 导出供外部调用的进度更新函数
async def update_security_task_progress(task_id: str, progress_data: dict):
    """
    更新安全扫描任务进度
    供 app.tasks.crawler_tasks 使用，以便 persistent 任务也能实时反馈进度
    """
    import logging
    from datetime import datetime
    logger = logging.getLogger(__name__)
    
    with _security_tasks_lock:
        # 如果任务不在内存中（可能是persistent任务），则初始化它
        if task_id not in _security_tasks:
            logger.info(f"Initializing in-memory state for persistent task {task_id}")
            _security_tasks[task_id] = {
                'id': task_id,
                'status': 'running',
                'target_domain': progress_data.get('target_domain', 'unknown'),
                'pages_scanned': 0,
                'issues_count': 0,
                'external_links_count': 0,
                'issues_count': 0,
                'external_links_count': 0,
                'created_at': datetime.now().isoformat(),
                'scanned_pages_list': []
            }
        
        task = _security_tasks[task_id]
        
        # 更新字段
        if 'status' in progress_data:
            task['status'] = progress_data['status']
            
        if 'pages_scanned' in progress_data:
            task['pages_scanned'] = progress_data['pages_scanned']
            
        if 'current_url' in progress_data:
            task['current_url'] = progress_data['current_url']
            
        if 'issues_count' in progress_data:
            task['issues_count'] = progress_data['issues_count']
            
        if 'external_links_count' in progress_data:
            task['external_links_count'] = progress_data['external_links_count']
            
        if 'latest_issues' in progress_data:
            task['latest_issues'] = progress_data['latest_issues']
            
        if 'latest_external_links' in progress_data:
            task['latest_external_links'] = progress_data['latest_external_links']

        if 'current_url' in progress_data and progress_data['current_url']:
            if 'scanned_pages_list' not in task:
                task['scanned_pages_list'] = []
            if progress_data['current_url'] not in task['scanned_pages_list']:
                 task['scanned_pages_list'].append(progress_data['current_url'])
