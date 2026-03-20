"""
RAG 处理器
负责文档的数据清洗、分段和向量化
"""

import logging
import re
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session

from app.models.policy_document import PolicyDocument
from app.models.knowledge_base import KnowledgeBase
from app.services.chunk_processor import ChunkProcessor, ChunkConfig, ParentChildConfig
from app.services.clean_processor import CleanProcessor

logger = logging.getLogger(__name__)


class RAGProcessor:
    """
    RAG 处理器
    
    处理流程：
    1. 数据清洗 - 根据知识库设置清洗文本
    2. 文本分段 - 根据知识库设置进行分段
    3. 向量化 - 将分段存储到向量数据库
    """
    
    def __init__(self, db: Session):
        self.db = db
        self.chunk_processor = ChunkProcessor()
        self.clean_processor = CleanProcessor()
    
    async def process_document(
        self,
        doc: PolicyDocument,
        force_reprocess: bool = False
    ) -> Dict[str, Any]:
        """
        处理单个文档
        
        Args:
            doc: 文档对象
            force_reprocess: 是否强制重新处理
            
        Returns:
            Dict: 处理结果
        """
        result = {
            'success': False,
            'doc_id': str(doc.id),
            'chunks_count': 0,
            'vectorized_count': 0,
            'message': ''
        }
        
        try:
            # 更新状态为正在处理
            doc.status = 'indexing'
            self.db.commit()
            
            # 获取知识库设置
            kb = self.db.query(KnowledgeBase).filter(
                KnowledgeBase.id == doc.knowledge_base_id
            ).first()
            
            if not kb:
                # 使用默认设置
                kb = KnowledgeBase(
                    segment_mode='general',
                    segment_identifier='\\n\\n',
                    max_segment_length=500,
                    overlap_length=50,
                    remove_extra_spaces=True,
                    remove_urls=True
                )
            
            # 1. 数据清洗
            cleaned_text = self._clean_text(doc.content, kb)
            
            if not cleaned_text or len(cleaned_text.strip()) < 10:
                result['message'] = '文档内容太短，跳过处理'
                doc.status = 'error'
                self.db.commit()
                return result
            
            # 2. 文本分段
            chunks = self._chunk_text(cleaned_text, str(doc.id), kb)
            result['chunks_count'] = len(chunks)
            
            if not chunks:
                result['message'] = '分段失败，没有生成有效分段'
                doc.status = 'error'
                self.db.commit()
                return result
            
            # 3. 向量化
            vectorized_count = await self._vectorize_chunks(
                doc=doc,
                chunks=chunks,
                kb=kb
            )
            result['vectorized_count'] = vectorized_count
            
            if vectorized_count > 0:
                result['success'] = True
                result['message'] = f'处理成功: {len(chunks)} 个分段, {vectorized_count} 个已向量化'
                doc.status = 'active'  # 恢复为活跃/可用状态
                self.db.commit()
            else:
                result['message'] = '向量化失败'
                doc.status = 'error'
                self.db.commit()
            
            return result
            
        except Exception as e:
            logger.error(f"处理文档失败 {doc.id}: {e}")
            result['message'] = f'处理失败: {str(e)}'
            return result
    
    def _clean_text(self, text: str, kb: KnowledgeBase) -> str:
        """
        清洗文本
        
        Args:
            text: 原始文本
            kb: 知识库设置
            
        Returns:
            str: 清洗后的文本
        """
        if not text:
            return ''
        
        cleaned = text
        
        # 移除多余空白
        if kb.remove_extra_spaces:
            # 保留段落结构，只压缩连续空格
            cleaned = re.sub(r'[ \t]+', ' ', cleaned)
            # 压缩多个连续换行为两个
            cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)
        
        # 移除URL和邮箱
        if kb.remove_urls:
            cleaned = re.sub(r'https?://[^\s]+', '', cleaned)
            cleaned = re.sub(r'[\w.-]+@[\w.-]+\.\w+', '', cleaned)
        
        # 移除HTML标签残留
        cleaned = re.sub(r'<[^>]+>', '', cleaned)
        
        # 移除特殊字符（保留中文、英文、数字、常见标点）
        cleaned = re.sub(r'[^\u4e00-\u9fa5a-zA-Z0-9\s.,;:!?，。；：！？、""''（）【】_\n-]', '', cleaned)
        
        return cleaned.strip()
    
    def _chunk_text(
        self,
        text: str,
        doc_id: str,
        kb: KnowledgeBase
    ) -> List[Dict[str, Any]]:
        """
        分段文本
        
        Args:
            text: 清洗后的文本
            doc_id: 文档ID
            kb: 知识库设置
            
        Returns:
            List[Dict]: 分段列表
        """
        segment_mode = kb.segment_mode or 'general'
        
        if segment_mode == 'parent-child':
            # 父子分段模式
            config = ParentChildConfig(
                parent_chunk_type=kb.parent_chunk_type or 'paragraph',
                parent_segment_identifier=kb.parent_segment_identifier or '\\n\\n',
                parent_max_length=kb.parent_max_length or 500,
                child_segment_identifier=kb.child_segment_identifier or '\\n',
                child_max_length=kb.child_max_length or 200,
                child_overlap_length=20
            )
            chunks = self.chunk_processor.chunk_parent_child(
                text=text,
                document_id=doc_id,
                config=config
            )
        else:
            # 通用分段模式
            config = ChunkConfig(
                segment_identifier=kb.segment_identifier or '\\n\\n',
                max_segment_length=kb.max_segment_length or 500,
                overlap_length=kb.overlap_length or 50
            )
            chunks = self.chunk_processor.chunk_general(
                text=text,
                document_id=doc_id,
                config=config
            )
        
        # 转换为字典格式
        return [
            {
                'id': chunk.id,
                'content': chunk.content,
                'chunk_index': chunk.chunk_index,
                'is_parent': chunk.is_parent,
                'parent_id': chunk.parent_id
            }
            for chunk in chunks
        ]
    
    async def _vectorize_chunks(
        self,
        doc: PolicyDocument,
        chunks: List[Dict[str, Any]],
        kb: KnowledgeBase
    ) -> int:
        """
        向量化分段
        
        Args:
            doc: 文档对象
            chunks: 分段列表
            kb: 知识库设置
            
        Returns:
            int: 成功向量化的数量
        """
        from app.models.system_config import SystemConfig
        from app.services.vectorization import get_vectorization_service
        
        # 获取向量化配置
        vector_configs = self.db.query(SystemConfig).filter(
            SystemConfig.category == 'vector'
        ).all()
        
        config_data = {}
        for item in vector_configs:
            config_data[item.key] = item.value
        
        if not config_data.get('enabled', False):
            logger.info("向量检索未启用，跳过向量化")
            return 0
        
        xinference_url = config_data.get('xinference_url', '')
        embedding_model = config_data.get('embedding_model', '')
        provider = config_data.get('provider', 'xinference')
        api_key = config_data.get('api_key', '')
        api_base_url = config_data.get('api_base_url', '')
        
        if not ((xinference_url and embedding_model) or (provider in ['siliconflow', 'openai'] and api_key)):
            logger.warning("向量化配置不完整")
            return 0
        
        try:
            # 获取向量化服务
            vectorization_service = await get_vectorization_service(
                xinference_url=xinference_url,
                embedding_model=embedding_model,
                provider=provider,
                api_key=api_key,
                api_base_url=api_base_url
            )
            
            # 准备分段文本
            chunk_texts = [chunk['content'] for chunk in chunks]
            
            # 批量向量化
            stats = await vectorization_service.index_document_chunks(
                doc_id=str(doc.id),
                chunks=chunk_texts,
                metadata={
                    'knowledge_base_id': doc.knowledge_base_id,
                    'title': doc.title,
                    'source_type': doc.source_type or 'crawler',
                    'source_url': doc.source_url or ''
                }
            )
            
            return stats.get('success', 0)
            
        except Exception as e:
            logger.error(f"向量化失败: {e}")
            return 0
    
    async def process_knowledge_base(
        self,
        kb_id: str,
        force_reprocess: bool = False
    ) -> Dict[str, Any]:
        """
        处理整个知识库的所有文档
        
        Args:
            kb_id: 知识库ID
            force_reprocess: 是否强制重新处理
            
        Returns:
            Dict: 处理结果统计
        """
        result = {
            'success': True,
            'total': 0,
            'processed': 0,
            'failed': 0,
            'chunks_total': 0,
            'vectorized_total': 0,
            'errors': []
        }
        
        # 获取知识库中的所有文档
        documents = self.db.query(PolicyDocument).filter(
            PolicyDocument.knowledge_base_id == kb_id
        ).all()
        
        result['total'] = len(documents)
        
        for doc in documents:
            try:
                doc_result = await self.process_document(doc, force_reprocess)
                
                if doc_result['success']:
                    result['processed'] += 1
                    result['chunks_total'] += doc_result['chunks_count']
                    result['vectorized_total'] += doc_result['vectorized_count']
                else:
                    result['failed'] += 1
                    result['errors'].append({
                        'doc_id': str(doc.id),
                        'title': doc.title,
                        'error': doc_result['message']
                    })
                    
            except Exception as e:
                result['failed'] += 1
                result['errors'].append({
                    'doc_id': str(doc.id),
                    'title': doc.title,
                    'error': str(e)
                })
        
        if result['failed'] > 0:
            result['success'] = False
        
        return result


async def process_document_rag(db: Session, doc: PolicyDocument) -> Dict[str, Any]:
    """
    便捷函数：处理单个文档的 RAG
    
    Args:
        db: 数据库会话
        doc: 文档对象
        
    Returns:
        Dict: 处理结果
    """
    processor = RAGProcessor(db)
    return await processor.process_document(doc)


async def process_knowledge_base_rag(db: Session, kb_id: str) -> Dict[str, Any]:
    """
    便捷函数：处理整个知识库的 RAG
    
    Args:
        db: 数据库会话
        kb_id: 知识库ID
        
    Returns:
        Dict: 处理结果
    """
    processor = RAGProcessor(db)
    return await processor.process_knowledge_base(kb_id)
