"""
知识库服务
实现IKnowledgeBase接口
需求: 1.4, 1.5, 5.2, 5.3
"""

from typing import List, Optional
from datetime import datetime, timezone, timedelta
from uuid import UUID
from sqlalchemy.orm import Session
from sqlalchemy import and_

from app.models.policy_document import PolicyDocument
from app.models.crawler_task import CrawlerTask
from app.schemas.policy_document import PolicyDocumentCreate, PolicyDocumentUpdate
from app.schemas.crawler_task import CrawlerTaskCreate, CrawlerTaskUpdate


# 东八区时区 (UTC+8)
CHINA_TIMEZONE = timezone(timedelta(hours=8))


def get_china_now():
    """获取中国时间（东八区 UTC+8）"""
    return datetime.now(CHINA_TIMEZONE).replace(tzinfo=None)


class KnowledgeBaseService:
    """
    知识库服务类
    提供文档和爬虫任务的CRUD操作
    """
    
    def __init__(self, db: Session):
        self.db = db
    
    # ========================================================================
    # 文档管理
    # ========================================================================
    
    def _prepare_extra_metadata(self, doc_data: PolicyDocumentCreate) -> dict:
        """准备额外的元数据，包含external_links"""
        meta = doc_data.metadata.copy() if doc_data.metadata else {}
        if doc_data.external_links:
            meta['external_links'] = doc_data.external_links
        return meta

    def save_document(self, doc_data: PolicyDocumentCreate, auto_rag: bool = True) -> str:
        """
        保存政策文档
        
        Args:
            doc_data: 文档数据
            auto_rag: 是否自动进行 RAG 处理（清洗、分段、向量化）
            
        Returns:
            str: 文档ID
            
        需求: 1.4, 8.1
        """
        # 创建文档对象
        doc = PolicyDocument(
            title=doc_data.title,
            content=doc_data.content,
            summary=doc_data.summary,
            source_url=doc_data.source_url,
            source_department=doc_data.source_department,
            source_type=doc_data.source_type,  # 信息源类型
            knowledge_base_id=doc_data.knowledge_base_id,  # 知识库ID
            publish_date=doc_data.publish_date,
            tags=doc_data.tags,
            extra_metadata=self._prepare_extra_metadata(doc_data),
            status='pending'  # 初始状态为待处理
        )
        
        # 生成内容指纹
        doc.update_content_hash()
        
        # 保存到数据库
        self.db.add(doc)
        self.db.commit()
        self.db.refresh(doc)
        
        doc_id = str(doc.id)

        # 自动进行 RAG 处理
        if auto_rag:
            self._trigger_rag_processing(doc_id)
        
        return doc_id
    
    def _trigger_rag_processing(self, doc_id: str) -> None:
        """
        触发 RAG 处理（数据清洗、分段、向量化）
        根据系统设置自动处理文档
        """
        import asyncio
        import logging
        import threading
        
        try:
            # 尝试获取当前事件循环
            try:
                loop = asyncio.get_running_loop()
                # 如果已经在异步环境中，创建任务
                loop.create_task(self._process_rag_async(doc_id))
                logging.debug(f"RAG 处理任务已创建: {doc_id}")
            except RuntimeError:
                # 没有运行中的事件循环，在新线程中运行
                def run_rag():
                    try:
                        new_loop = asyncio.new_event_loop()
                        asyncio.set_event_loop(new_loop)
                        try:
                            result = new_loop.run_until_complete(self._process_rag_async(doc_id))
                            if result['success']:
                                logging.info(f"文档 RAG 处理成功: {doc_id}, {result['chunks_count']} 个分段, {result['vectorized_count']} 个已向量化")
                            else:
                                logging.warning(f"文档 RAG 处理失败: {doc_id}, {result['message']}")
                        finally:
                            new_loop.close()
                    except Exception as e:
                        logging.error(f"RAG 处理线程异常: {doc_id}, {e}")
                
                # 在后台线程中执行 RAG 处理
                rag_thread = threading.Thread(target=run_rag, daemon=True)
                rag_thread.start()
                logging.debug(f"RAG 处理线程已启动: {doc_id}")
                
        except Exception as e:
            logging.warning(f"RAG 处理触发失败，文档已保存: {e}")
    
    async def _process_rag_async(self, doc_id: str):
        """异步处理 RAG"""
        db = None
        try:
            from app.database import init_engine, SessionLocal
            from app.services.rag_processor import process_document_rag
            init_engine()
            db = SessionLocal()
            doc = db.query(PolicyDocument).filter(PolicyDocument.id == UUID(doc_id)).first()
            if not doc:
                return {
                    'success': False,
                    'doc_id': doc_id,
                    'chunks_count': 0,
                    'vectorized_count': 0,
                    'message': '文档不存在'
                }
            result = await process_document_rag(db, doc)
            import logging
            if result['success']:
                logging.info(f"文档 RAG 处理成功: {doc_id}, {result['chunks_count']} 个分段")
            else:
                logging.warning(f"文档 RAG 处理失败: {doc_id}, {result['message']}")
            return result
        except Exception as e:
            import logging
            logging.error(f"文档 RAG 处理异常: {doc_id}, {e}")
            return {
                'success': False,
                'doc_id': doc_id,
                'chunks_count': 0,
                'vectorized_count': 0,
                'message': f'处理异常: {e}'
            }
        finally:
            if db is not None:
                db.close()
    
    def update_document(self, doc_id: UUID, doc_data: PolicyDocumentUpdate) -> None:
        """
        更新政策文档
        
        Args:
            doc_id: 文档ID
            doc_data: 更新数据
            
        需求: 5.2
        """
        doc = self.db.query(PolicyDocument).filter(PolicyDocument.id == doc_id).first()
        
        if not doc:
            raise ValueError(f"Document with id {doc_id} not found")
        
        # 更新字段
        update_data = doc_data.model_dump(exclude_unset=True)
        
        # 处理extra_metadata
        if 'metadata' in update_data or 'external_links' in update_data:
             current_meta = dict(doc.extra_metadata) if doc.extra_metadata else {}
             
             if 'metadata' in update_data:
                 new_meta = update_data.pop('metadata')
                 if new_meta:
                     current_meta.update(new_meta)
                     
             if 'external_links' in update_data:
                 current_meta['external_links'] = update_data.pop('external_links')
             
             doc.extra_metadata = current_meta

        for field, value in update_data.items():
            setattr(doc, field, value)
        
        # 如果内容更新了，重新生成哈希
        if 'content' in update_data:
            doc.update_content_hash()
        
        # 更新时间戳（使用中国时间）
        doc.last_update_date = get_china_now()
        
        self.db.commit()
    
    def get_document(self, doc_id: UUID) -> Optional[PolicyDocument]:
        """
        获取政策文档
        
        Args:
            doc_id: 文档ID
            
        Returns:
            Optional[PolicyDocument]: 文档对象，不存在则返回None
        """
        return self.db.query(PolicyDocument).filter(PolicyDocument.id == doc_id).first()
    
    def get_document_by_url(self, source_url: str) -> Optional[PolicyDocument]:
        """
        根据URL获取文档
        用于检测重复
        
        Args:
            source_url: 来源URL
            
        Returns:
            Optional[PolicyDocument]: 文档对象
            
        需求: 1.5
        """
        return self.db.query(PolicyDocument).filter(
            PolicyDocument.source_url == source_url
        ).first()
    
    def get_document_by_content_hash(self, content_hash: str) -> Optional[PolicyDocument]:
        """
        根据内容哈希获取文档
        用于检测重复内容
        
        Args:
            content_hash: 内容哈希
            
        Returns:
            Optional[PolicyDocument]: 文档对象
            
        需求: 1.5
        """
        return self.db.query(PolicyDocument).filter(
            PolicyDocument.content_hash == content_hash
        ).first()
    
    def check_urls_exist(self, urls: list[str]) -> dict[str, Optional[int]]:
        """
        批量检查URL是否存在于知识库
        
        Args:
            urls: URL列表
            
        Returns:
            dict[str, Optional[int]]: URL到文档ID的映射，不存在则为None
        """
        # 查询所有匹配的文档
        docs = self.db.query(PolicyDocument).filter(
            PolicyDocument.source_url.in_(urls)
        ).all()
        
        # 初始化结果字典
        result = {url: None for url in urls}
        
        # 填充存在的文档ID
        for doc in docs:
            result[doc.source_url] = doc.id
        
        return result
    
    def delete_document(self, doc_id: UUID) -> None:
        """
        删除政策文档
        
        如果是默认知识库的文档，会自动级联删除对应的智能默认知识库文档
        同时删除 Qdrant 向量库中的向量数据
        
        Args:
            doc_id: 文档ID
        """
        import logging
        import asyncio
        logger = logging.getLogger(__name__)
        
        doc = self.db.query(PolicyDocument).filter(PolicyDocument.id == doc_id).first()
        
        if doc:
            # 删除向量数据
            try:
                from app.services.vectorization import get_vectorization_service
                
                # 尝试获取事件循环
                try:
                    loop = asyncio.get_running_loop()
                    # 在异步环境中
                    asyncio.create_task(self._delete_vectors_async(str(doc_id)))
                except RuntimeError:
                    # 不在异步环境中，同步执行
                    loop = asyncio.new_event_loop()
                    asyncio.set_event_loop(loop)
                    try:
                        vectorization_service = loop.run_until_complete(get_vectorization_service())
                        vectorization_service.delete_document_vectors(str(doc_id))
                        logger.info(f"删除文档向量: {doc_id}")
                    finally:
                        loop.close()
            except Exception as e:
                logger.error(f"删除文档向量失败: {doc_id}, {e}")
                # 向量删除失败不影响文档删除
            
            # 检查是否需要级联删除
            if doc.knowledge_base_id == 'default':
                # 删除 Default -> 删除 Smart
                try:
                    if doc.source_url:
                        smart_url = f"{doc.source_url}#smart"
                        smart_doc = self.db.query(PolicyDocument).filter(
                            PolicyDocument.source_url == smart_url,
                            PolicyDocument.knowledge_base_id == 'smart_default'
                        ).first()
                        if smart_doc:
                            # 也删除智能文档的向量
                            try:
                                from app.services.vectorization import get_vectorization_service
                                try:
                                    loop = asyncio.get_running_loop()
                                    asyncio.create_task(self._delete_vectors_async(str(smart_doc.id)))
                                except RuntimeError:
                                    loop = asyncio.new_event_loop()
                                    asyncio.set_event_loop(loop)
                                    try:
                                        vectorization_service = loop.run_until_complete(get_vectorization_service())
                                        vectorization_service.delete_document_vectors(str(smart_doc.id))
                                        logger.info(f"删除智能文档向量: {smart_doc.id}")
                                    finally:
                                        loop.close()
                            except Exception as e:
                                logger.error(f"删除智能文档向量失败: {smart_doc.id}, {e}")
                            
                            self.db.delete(smart_doc)
                            logger.info(f"级联删除智能文档: {smart_doc.id} (来源于 {doc.id})")
                except Exception as e:
                    logger.error(f"级联删除智能文档失败: {e}")
            
            elif doc.knowledge_base_id == 'smart_default' and doc.source_url and doc.source_url.endswith('#smart'):
                # 删除 Smart -> 删除 Default
                try:
                    original_url = doc.source_url[:-6]  # 移除 #smart
                    original_doc = self.db.query(PolicyDocument).filter(
                        PolicyDocument.source_url == original_url,
                        PolicyDocument.knowledge_base_id == 'default'
                    ).first()
                    if original_doc:
                        # 也删除原文档的向量
                        try:
                            from app.services.vectorization import get_vectorization_service
                            try:
                                loop = asyncio.get_running_loop()
                                asyncio.create_task(self._delete_vectors_async(str(original_doc.id)))
                            except RuntimeError:
                                loop = asyncio.new_event_loop()
                                asyncio.set_event_loop(loop)
                                try:
                                    vectorization_service = loop.run_until_complete(get_vectorization_service())
                                    vectorization_service.delete_document_vectors(str(original_doc.id))
                                    logger.info(f"删除原文档向量: {original_doc.id}")
                                finally:
                                    loop.close()
                        except Exception as e:
                            logger.error(f"删除原文档向量失败: {original_doc.id}, {e}")
                            
                        self.db.delete(original_doc)
                        logger.info(f"级联删除原文档: {original_doc.id} (来源于智能文档 {doc.id})")
                except Exception as e:
                    logger.error(f"级联删除原文档失败: {e}")
            
            self.db.delete(doc)
            self.db.commit()
    
    async def _delete_vectors_async(self, doc_id: str):
        """异步删除向量"""
        try:
            from app.services.vectorization import get_vectorization_service
            vectorization_service = await get_vectorization_service()
            vectorization_service.delete_document_vectors(doc_id)
            import logging
            logging.info(f"异步删除文档向量成功: {doc_id}")
        except Exception as e:
            import logging
            logging.error(f"异步删除文档向量失败: {doc_id}, {e}")
    
    def list_documents(
        self,
        status: Optional[str] = None,
        department: Optional[str] = None,
        limit: Optional[int] = None
    ) -> List[PolicyDocument]:
        """
        列出文档
        
        Args:
            status: 文档状态过滤（'active', 'expired', 'archived'）
            department: 部门过滤
            limit: 返回数量限制
            
        Returns:
            List[PolicyDocument]: 文档列表
        """
        query = self.db.query(PolicyDocument)
        
        # 应用过滤条件
        if status:
            query = query.filter(PolicyDocument.status == status)
        
        if department:
            query = query.filter(PolicyDocument.source_department == department)
        
        # 按发布日期降序排列
        query = query.order_by(PolicyDocument.publish_date.desc())
        
        # 应用限制
        if limit:
            query = query.limit(limit)
        
        return query.all()
    
    # ========================================================================
    # 批量操作
    # ========================================================================
    
    def batch_save_documents(self, docs_data: List[PolicyDocumentCreate]) -> List[str]:
        """
        批量保存文档
        
        Args:
            docs_data: 文档数据列表
            
        Returns:
            List[str]: 文档ID列表
        """
        doc_ids = []
        
        for doc_data in docs_data:
            # 检查是否已存在（基于URL）
            existing_doc = self.get_document_by_url(doc_data.source_url)
            
            if existing_doc:
                # 更新现有文档
                update_data = PolicyDocumentUpdate(
                    title=doc_data.title,
                    content=doc_data.content,
                    summary=doc_data.summary,
                    source_department=doc_data.source_department,
                    publish_date=doc_data.publish_date,
                    tags=doc_data.tags,
                    metadata=doc_data.metadata,
                    external_links=doc_data.external_links
                )
                self.update_document(existing_doc.id, update_data)
                doc_ids.append(str(existing_doc.id))
            else:
                # 创建新文档
                doc_id = self.save_document(doc_data)
                doc_ids.append(doc_id)
        
        return doc_ids
    
    def mark_expired_documents(self, before_date: datetime) -> int:
        """
        标记过期文档
        
        Args:
            before_date: 截止日期，此日期之前发布的文档将被标记为过期
            
        Returns:
            int: 标记的文档数量
            
        需求: 5.3
        """
        result = self.db.query(PolicyDocument).filter(
            and_(
                PolicyDocument.publish_date < before_date,
                PolicyDocument.status == 'active'
            )
        ).update(
            {PolicyDocument.status: 'expired'},
            synchronize_session=False
        )
        
        self.db.commit()
        return result
    
    # ========================================================================
    # 爬虫任务管理
    # ========================================================================
    
    def save_crawler_task(self, task_data: CrawlerTaskCreate) -> str:
        """
        保存爬虫任务
        
        Args:
            task_data: 任务数据
            
        Returns:
            str: 任务ID
        """
        # 将CrawlRuleSchema转换为字典
        rules_dict = [rule.model_dump() for rule in task_data.crawl_rules]
        
        task = CrawlerTask(
            name=task_data.name,
            description=task_data.description,
            target_url=task_data.target_url,
            crawl_rules=rules_dict,
            schedule=task_data.schedule
        )
        
        self.db.add(task)
        self.db.commit()
        self.db.refresh(task)
        
        return str(task.id)
    
    def get_crawler_task(self, task_id: UUID) -> Optional[CrawlerTask]:
        """
        获取爬虫任务
        
        Args:
            task_id: 任务ID
            
        Returns:
            Optional[CrawlerTask]: 任务对象
        """
        return self.db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
    
    def list_crawler_tasks(self, status: Optional[str] = None) -> List[CrawlerTask]:
        """
        列出爬虫任务
        
        Args:
            status: 可选的状态过滤
            
        Returns:
            List[CrawlerTask]: 任务列表
        """
        query = self.db.query(CrawlerTask)
        
        if status:
            query = query.filter(CrawlerTask.status == status)
        
        return query.all()
    
    def update_crawler_task_status(self, task_id: UUID, status: str) -> None:
        """
        更新爬虫任务状态
        
        Args:
            task_id: 任务ID
            status: 新状态
        """
        task = self.db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
        
        if not task:
            raise ValueError(f"Task with id {task_id} not found")
        
        task.status = status
        task.updated_at = get_china_now()
        
        self.db.commit()
    
    def update_crawler_task(self, task_id: UUID, task_data: CrawlerTaskUpdate) -> None:
        """
        更新爬虫任务
        
        Args:
            task_id: 任务ID
            task_data: 更新数据
        """
        task = self.db.query(CrawlerTask).filter(CrawlerTask.id == task_id).first()
        
        if not task:
            raise ValueError(f"Task with id {task_id} not found")
        
        # 更新字段
        update_data = task_data.model_dump(exclude_unset=True)
        
        # 特殊处理crawl_rules
        if 'crawl_rules' in update_data and update_data['crawl_rules']:
            update_data['crawl_rules'] = [rule.model_dump() for rule in update_data['crawl_rules']]
        
        for field, value in update_data.items():
            setattr(task, field, value)
        
        task.updated_at = get_china_now()
        
        self.db.commit()
