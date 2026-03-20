"""
文档索引 Celery 任务
参考 Dify 的实现方式，提供可靠的异步处理和详细进度反馈

ETL 流程:
1. Extract: 从数据库获取文档内容
2. Transform: 使用 CleanProcessor 清洗文本
3. Split: 使用 ChunkProcessor 分段
4. Load: 生成向量并存储到 Qdrant
"""
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

from app.schemas.indexing import (
    IndexingStage,
    IndexingConfig,
    ProgressStatus
)
from app.services.progress_tracker import (
    ProgressTracker,
    get_progress_tracker,
    generate_task_id
)
from app.services.clean_processor import CleanProcessor, CleanConfig
from app.services.chunk_processor import ChunkProcessor, ChunkConfig, ParentChildConfig

logger = logging.getLogger(__name__)

# 尝试导入 Celery
try:
    from celery import shared_task
    CELERY_AVAILABLE = True
except ImportError:
    CELERY_AVAILABLE = False
    # 创建一个假的装饰器
    def shared_task(*args, **kwargs):
        def decorator(func):
            return func
        return decorator


def run_indexing_task(
    task_id: str,
    knowledge_base_id: str,
    document_ids: List[str],
    config: Dict[str, Any]
) -> Dict[str, Any]:
    """
    执行索引任务的核心逻辑
    可以被 Celery 任务调用，也可以同步执行
    
    Args:
        task_id: 任务ID
        knowledge_base_id: 知识库ID
        document_ids: 文档ID列表
        config: 索引配置
    
    Returns:
        处理结果
    """
    import asyncio
    
    # 获取或创建事件循环
    try:
        loop = asyncio.get_event_loop()
    except RuntimeError:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
    
    # 运行异步任务
    return loop.run_until_complete(
        _async_indexing_task(task_id, knowledge_base_id, document_ids, config)
    )


async def _async_indexing_task(
    task_id: str,
    knowledge_base_id: str,
    document_ids: List[str],
    config: Dict[str, Any]
) -> Dict[str, Any]:
    """
    异步执行索引任务
    """
    from app.database import SessionLocal, init_engine
    from app.models.policy_document import PolicyDocument
    from app.services.vectorization import get_vectorization_service
    from app.models.system_config import SystemConfig
    import json
    
    tracker = get_progress_tracker(task_id, knowledge_base_id)
    tracker.initialize()
    
    result = {
        'task_id': task_id,
        'success': False,
        'processed': 0,
        'failed': 0,
        'total': 0,
        'message': ''
    }
    
    # 确保数据库引擎已初始化
    if SessionLocal is None:
        init_engine()
        from app.database import SessionLocal as SL
        db = SL()
    else:
        db = SessionLocal()
    
    try:
        # 阶段1: 获取配置
        tracker.update_stage(IndexingStage.PARSING, "正在获取配置...")
        
        # 获取向量化配置 - 使用正确的字段名 category 和 key
        vector_configs = db.query(SystemConfig).filter(
            SystemConfig.category == 'vector'
        ).all()
        
        # 将配置项转换为字典
        config_data = {}
        for item in vector_configs:
            config_data[item.key] = item.value
        
        logger.info(f"向量化配置: {config_data}")
        
        if not config_data:
            tracker.set_error("未配置向量检索", "parsing")
            result['message'] = "未配置向量检索"
            return result
        
        # 处理 enabled 字段 - 数据库中可能是字符串 'True'/'False'
        enabled_value = config_data.get('enabled', False)
        if isinstance(enabled_value, str):
            enabled_value = enabled_value.lower() == 'true'
        
        logger.info(f"向量检索启用状态: {enabled_value} (原始值: {config_data.get('enabled')})")
        
        if not enabled_value:
            tracker.set_error("向量检索未启用", "parsing")
            result['message'] = "向量检索未启用"
            return result
        
        # 获取配置参数
        provider = config_data.get('provider', 'xinference')
        xinference_url = config_data.get('xinference_url', '')
        embedding_model = config_data.get('embedding_model', '')
        api_key = config_data.get('api_key', '')
        api_base_url = config_data.get('api_base_url', 'https://api.siliconflow.cn/v1')
        
        logger.info(f"向量化配置 - provider: {provider}, model: {embedding_model}")
        logger.info(f"API key 长度: {len(api_key) if api_key else 0}, 前缀: {api_key[:10] if api_key and len(api_key) > 10 else 'N/A'}")
        
        # 根据provider检查必要配置
        if provider in ['siliconflow', 'openai']:
            if not api_key:
                tracker.set_error("API密钥未配置", "parsing")
                result['message'] = "API密钥未配置"
                return result
            if not embedding_model:
                tracker.set_error("Embedding模型未配置", "parsing")
                result['message'] = "Embedding模型未配置"
                return result
        else:
            # Xinference
            if not xinference_url or not embedding_model:
                tracker.set_error("向量化配置不完整", "parsing")
                result['message'] = "向量化配置不完整"
                return result
        
        # 阶段2: 获取文档
        tracker.update_stage(IndexingStage.PARSING, "正在获取文档...")
        
        if document_ids:
            documents = db.query(PolicyDocument).filter(
                PolicyDocument.id.in_(document_ids),
                PolicyDocument.knowledge_base_id == knowledge_base_id
            ).all()
        else:
            documents = db.query(PolicyDocument).filter(
                PolicyDocument.knowledge_base_id == knowledge_base_id
            ).all()
        
        if not documents:
            tracker.update_stage(IndexingStage.COMPLETED, "知识库中没有文档")
            result['success'] = True
            result['message'] = "知识库中没有文档"
            return result
        
        total_docs = len(documents)
        result['total'] = total_docs
        tracker.set_totals(total_documents=total_docs)
        tracker.update_stage(IndexingStage.PARSING, f"找到 {total_docs} 个文档")
        
        # ========== ETL 阶段 2: Transform (清洗) ==========
        tracker.update_stage(IndexingStage.CLEANING, "正在清洗文档内容...")
        
        # 从知识库获取分段设置（与预览步骤保持一致）
        from app.models.knowledge_base import KnowledgeBase
        
        kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == knowledge_base_id).first()
        
        # 获取分段参数（使用知识库设置，与前端预览一致）
        segment_mode = kb.segment_mode if kb else 'general'
        segment_identifier = kb.segment_identifier if kb else '\\n\\n'
        max_segment_length = kb.max_segment_length if kb else 500
        overlap_length = kb.overlap_length if kb else 50
        remove_extra_spaces = kb.remove_extra_spaces if kb else True
        remove_urls = kb.remove_urls if kb else True
        
        # 父子分段设置
        parent_chunk_type = kb.parent_chunk_type if kb else 'paragraph'
        parent_segment_identifier = kb.parent_segment_identifier if kb else '\\n\\n'
        parent_max_length = kb.parent_max_length if kb else 500
        child_segment_identifier = kb.child_segment_identifier if kb else '\\n'
        child_max_length = kb.child_max_length if kb else 200
        
        logger.info(f"分段模式: {segment_mode}")
        logger.info(f"分段设置: identifier='{repr(segment_identifier)}', max_length={max_segment_length}, overlap={overlap_length}")
        logger.info(f"预处理设置: remove_extra_spaces={remove_extra_spaces}, remove_urls={remove_urls}")
        
        # 初始化清洗处理器
        clean_config = CleanConfig(
            remove_extra_spaces=remove_extra_spaces,
            remove_urls=remove_urls,
            remove_emails=remove_urls,  # 与 remove_urls 保持一致
            fix_unicode=True,
            remove_html_tags=True  # 移除 HTML 标签
        )
        clean_processor = CleanProcessor(clean_config)
        
        # 初始化分段处理器
        chunk_processor = ChunkProcessor()
        
        # ========== ETL 阶段 3: Split (分段) ==========
        tracker.update_stage(IndexingStage.SPLITTING, "正在准备文档分段...")
        
        all_chunks = []
        for doc in documents:
            content = doc.content or ""
            title = doc.title or ""
            
            # 如果内容为空，只使用标题
            if not content.strip():
                all_chunks.append({
                    'doc_id': str(doc.id),
                    'chunk_index': 0,
                    'text': title,
                    'metadata': {
                        'knowledge_base_id': knowledge_base_id,
                        'document_id': str(doc.id),
                        'title': title,
                        'chunk_index': 0,
                        'total_chunks': 1,
                        'source_type': doc.source_type or 'unknown',
                        'source_url': doc.source_url or ''
                    }
                })
                continue
            
            # 清洗文档内容
            # 注意：先分段再清洗每个分段，避免清洗破坏分段标识符
            
            # 根据分段模式选择处理方式
            if segment_mode == 'parent-child':
                # 父子分段模式
                pc_config = ParentChildConfig(
                    parent_chunk_type=parent_chunk_type,
                    parent_segment_identifier=parent_segment_identifier,
                    parent_max_length=parent_max_length,
                    child_segment_identifier=child_segment_identifier,
                    child_max_length=child_max_length,
                    child_overlap_length=overlap_length
                )
                
                chunks = chunk_processor.chunk_parent_child(
                    text=content,
                    document_id=str(doc.id),
                    config=pc_config,
                    metadata={
                        'knowledge_base_id': knowledge_base_id,
                        'title': title,
                        'source_type': doc.source_type or 'unknown',
                        'source_url': doc.source_url or ''
                    }
                )
                
                # 转换为字典格式并清洗内容
                for chunk in chunks:
                    cleaned_content = clean_processor.clean(chunk.content)
                    if cleaned_content.strip():
                        # 第一个分段包含标题
                        if chunk.chunk_index == 0 and not chunk.is_parent:
                            cleaned_content = f"{title}\n\n{cleaned_content}"
                        
                        all_chunks.append({
                            'doc_id': str(doc.id),
                            'chunk_index': chunk.chunk_index,
                            'text': cleaned_content,
                            'metadata': {
                                **chunk.metadata,
                                'knowledge_base_id': knowledge_base_id,
                                'title': title,
                                'is_parent': chunk.is_parent,
                                'parent_id': chunk.parent_id
                            }
                        })
            else:
                # 通用分段模式
                chunk_config = ChunkConfig(
                    segment_identifier=segment_identifier,
                    max_segment_length=max_segment_length,
                    overlap_length=overlap_length
                )
                
                chunks = chunk_processor.chunk_general(
                    text=content,
                    document_id=str(doc.id),
                    config=chunk_config,
                    metadata={
                        'knowledge_base_id': knowledge_base_id,
                        'title': title,
                        'source_type': doc.source_type or 'unknown',
                        'source_url': doc.source_url or ''
                    }
                )
                
                # 转换为字典格式并清洗内容
                for chunk in chunks:
                    cleaned_content = clean_processor.clean(chunk.content)
                    if cleaned_content.strip():
                        # 第一个分段包含标题
                        if chunk.chunk_index == 0:
                            cleaned_content = f"{title}\n\n{cleaned_content}"
                        
                        all_chunks.append({
                            'doc_id': str(doc.id),
                            'chunk_index': chunk.chunk_index,
                            'text': cleaned_content,
                            'metadata': {
                                **chunk.metadata,
                                'knowledge_base_id': knowledge_base_id,
                                'title': title
                            }
                        })
        
            # 如果没有生成任何分段，至少保留标题
            doc_chunks = [c for c in all_chunks if c['doc_id'] == str(doc.id)]
            if not doc_chunks and title.strip():
                all_chunks.append({
                    'doc_id': str(doc.id),
                    'chunk_index': 0,
                    'text': title,
                    'metadata': {
                        'knowledge_base_id': knowledge_base_id,
                        'document_id': str(doc.id),
                        'title': title,
                        'chunk_index': 0,
                        'total_chunks': 1,
                        'source_type': doc.source_type or 'unknown',
                        'source_url': doc.source_url or ''
                    }
                })
        
        total_chunks = len(all_chunks)
        tracker.set_totals(total_documents=total_docs, total_chunks=total_chunks)
        tracker.update_stage(IndexingStage.SPLITTING, f"准备了 {total_chunks} 个分段（来自 {total_docs} 个文档）")
        logger.info(f"文档分段完成: {total_docs} 个文档 -> {total_chunks} 个分段")
        
        # ========== ETL 阶段 4: Load (向量化) ==========
        tracker.update_stage(IndexingStage.INDEXING, "正在初始化向量化服务...")
        
        # 先测试连接 - 使用 urllib 避免 httpx 代理问题
        import urllib.request
        import ssl
        
        try:
            if provider in ['siliconflow', 'openai']:
                # 硅基流动/OpenAI兼容API
                test_url = f"{api_base_url.rstrip('/')}/embeddings"
                test_data = json.dumps({
                    "model": embedding_model,
                    "input": "连接测试",
                    "encoding_format": "float"
                }).encode('utf-8')
                
                req = urllib.request.Request(test_url, data=test_data, headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                    "User-Agent": "CampusKnowledge/1.0"
                })
                
                # 创建SSL上下文
                ssl_context = ssl.create_default_context()
                
                with urllib.request.urlopen(req, timeout=60, context=ssl_context) as response:
                    if response.status != 200:
                        error_msg = f"Embedding服务返回错误: {response.status}"
                        logger.error(error_msg)
                        tracker.set_error(error_msg, "indexing")
                        result['message'] = error_msg
                        return result
            else:
                # Xinference - 使用 urllib
                test_url = f"{xinference_url.rstrip('/')}/v1/embeddings"
                test_data = json.dumps({
                    "model": embedding_model,
                    "input": "连接测试"
                }).encode('utf-8')
                
                req = urllib.request.Request(test_url, data=test_data, headers={
                    "Content-Type": "application/json"
                })
                
                with urllib.request.urlopen(req, timeout=30) as response:
                    if response.status != 200:
                        error_msg = f"Xinference服务返回错误: {response.status}"
                        logger.error(error_msg)
                        tracker.set_error(error_msg, "indexing")
                        result['message'] = error_msg
                        return result
                        
        except urllib.error.HTTPError as e:
            if e.code == 401:
                error_msg = "API密钥无效"
            elif e.code == 404:
                error_msg = f"Embedding模型 {embedding_model} 未找到"
            else:
                error_msg = f"Embedding服务返回错误: {e.code} - {e.reason!r}"
            logger.error(error_msg)
            tracker.set_error(error_msg, "indexing")
            result['message'] = error_msg
            return result
        except urllib.error.URLError as e:
            service_name = "API服务" if provider in ['siliconflow', 'openai'] else "Xinference服务"
            error_msg = f"无法连接到{service_name}: {str(e.reason)}"
            logger.error(error_msg)
            tracker.set_error(error_msg, "indexing")
            result['message'] = error_msg
            return result
        except Exception as e:
            error_msg = f"测试Embedding服务失败: {e!r}"
            logger.error(error_msg)
            tracker.set_error(error_msg, "indexing")
            result['message'] = error_msg
            return result
        
        tracker.update_stage(IndexingStage.INDEXING, "Embedding服务连接成功，开始向量化...")
        
        # 设置初始进度为10%，表示已经开始处理
        tracker.update_progress(
            processed_chunks=0,
            total_chunks=total_chunks,
            processed_documents=0,
            total_documents=total_docs,
            current_item="正在初始化向量化..."
        )
        
        vectorization_service = await get_vectorization_service(
            xinference_url=xinference_url,
            embedding_model=embedding_model,
            provider=provider,
            api_key=api_key,
            api_base_url=api_base_url
        )
        
        processed = 0
        failed = 0
        batch_size = config.get('batch_size', 10)
        import time as time_module
        
        # 根据 provider 设置请求间隔（避免触发速率限制）
        request_delay = 0.5 if provider in ['siliconflow', 'openai'] else 0.1
        
        for i, chunk in enumerate(all_chunks):
            try:
                tracker.update_progress(
                    processed_chunks=i,
                    total_chunks=total_chunks,
                    processed_documents=processed,
                    total_documents=total_docs,
                    current_item=f"正在向量化: {chunk['metadata'].get('title', '未知文档')[:30]}... (分段 {chunk.get('chunk_index', 0)+1})"
                )
                
                # 生成唯一的chunk ID（文档ID + 分段索引）
                chunk_id = f"{chunk['doc_id']}_{chunk.get('chunk_index', 0)}"
                logger.info(f"开始向量化分段 {i+1}/{total_chunks}: {chunk_id}")
                
                success = await vectorization_service.index_document(
                    doc_id=chunk_id,
                    text=chunk['text'],
                    metadata=chunk['metadata']
                )
                
                logger.info(f"分段 {chunk_id} 向量化结果: {success}")
                
                if success:
                    processed += 1
                else:
                    failed += 1
                    tracker.increment_failed()
                    logger.warning(f"分段 {chunk_id} 向量化返回 False")
                    
            except Exception as e:
                logger.error(f"分段 {chunk_id} 向量化失败: {e}")
                failed += 1
                tracker.increment_failed()
            
            # 更新进度
            tracker.update_progress(
                processed_chunks=i + 1,
                total_chunks=total_chunks,
                processed_documents=processed,
                total_documents=total_docs
            )
            
            # 添加请求间隔，避免触发 API 速率限制
            if i < len(all_chunks) - 1:
                time_module.sleep(request_delay)
        
        # 完成
        result['processed'] = processed
        result['failed'] = failed
        
        # 最终更新进度，确保 processed_documents 正确
        tracker.update_progress(
            processed_chunks=total_chunks,
            total_chunks=total_chunks,
            processed_documents=processed,
            total_documents=total_docs
        )
        
        logger.info(f"向量化完成统计: processed_chunks={processed}, failed_chunks={failed}, total_chunks={total_chunks}, total_docs={total_docs}")
        
        # 更新知识库的向量数量
        try:
            from app.models.knowledge_base import KnowledgeBase
            kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == knowledge_base_id).first()
            if kb:
                # 向量数量 = 成功处理的 chunk 数量
                kb.vector_count = processed
                kb.updated_at = datetime.utcnow()
                db.commit()
                logger.info(f"已更新知识库 {knowledge_base_id} 的向量数量为 {processed}")
            else:
                logger.warning(f"未找到知识库 {knowledge_base_id}，无法更新向量数量")
        except Exception as e:
            logger.error(f"更新知识库向量数量失败: {e}")
            db.rollback()
        
        if failed > 0:
            message = f"向量化完成: {processed} 个向量成功, {failed} 个失败 (共 {total_docs} 个文档)"
            tracker.complete(message)
        else:
            message = f"向量化完成: {processed} 个向量 (来自 {total_docs} 个文档)"
            tracker.complete(message)
        
        result['success'] = True
        result['message'] = message
        
    except Exception as e:
        logger.error(f"索引任务失败: {e}")
        tracker.set_error(str(e), "indexing")
        result['message'] = str(e)
        
    finally:
        db.close()
    
    return result


if CELERY_AVAILABLE:
    @shared_task(bind=True, max_retries=3, default_retry_delay=5)
    def celery_indexing_task(
        self,
        task_id: str,
        knowledge_base_id: str,
        document_ids: List[str],
        config: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Celery 索引任务
        """
        try:
            return run_indexing_task(task_id, knowledge_base_id, document_ids, config)
        except Exception as e:
            logger.error(f"Celery 任务失败: {e!r}")
            # 更新状态为失败
            tracker = get_progress_tracker(task_id, knowledge_base_id)
            tracker.set_error(str(e), "indexing")
            raise


def start_indexing_task(
    knowledge_base_id: str,
    document_ids: List[str] = None,
    config: Dict[str, Any] = None,
    use_celery: bool = True
) -> Dict[str, Any]:
    """
    启动索引任务
    
    Args:
        knowledge_base_id: 知识库ID
        document_ids: 文档ID列表（可选）
        config: 索引配置（可选）
        use_celery: 是否使用 Celery（默认True）
    
    Returns:
        包含 task_id 的响应
    """
    task_id = generate_task_id()
    config = config or {}
    document_ids = document_ids or []
    
    # 初始化进度追踪器
    tracker = get_progress_tracker(task_id, knowledge_base_id)
    tracker.initialize()
    
    if use_celery and CELERY_AVAILABLE:
        try:
            # 尝试使用 Celery
            from app.celery_app import celery_app
            celery_indexing_task.delay(task_id, knowledge_base_id, document_ids, config)
            logger.info(f"Celery 任务已提交: {task_id}")
            return {
                'success': True,
                'task_id': task_id,
                'status': 'queued',
                'message': '任务已提交到队列'
            }
        except Exception as e:
            logger.warning(f"Celery 不可用，回退到同步处理: {e}")
    
    # 同步执行（使用线程避免阻塞）
    import threading
    
    def run_sync():
        try:
            run_indexing_task(task_id, knowledge_base_id, document_ids, config)
        except Exception as e:
            logger.error(f"同步任务失败: {e}")
            tracker.set_error(str(e), "indexing")
    
    thread = threading.Thread(target=run_sync, daemon=True)
    thread.start()
    
    return {
        'success': True,
        'task_id': task_id,
        'status': 'processing',
        'message': '任务已开始处理'
    }
