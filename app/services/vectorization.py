"""
向量化服务
负责文档的向量化和存储到Qdrant
"""

import logging
from typing import List, Dict, Any, Optional
from uuid import UUID
import asyncio

from qdrant_client import QdrantClient
from qdrant_client.models import PointStruct, VectorParams, Distance, Filter, FieldCondition, MatchValue

from app.config import settings

logger = logging.getLogger(__name__)

# BGE-large-zh-v1.5 的向量维度是 1024
DEFAULT_VECTOR_SIZE = 1024


class VectorizationService:
    """
    向量化服务
    负责文档的向量化、存储和检索
    支持 Xinference 和 硅基流动/OpenAI 兼容API
    """
    
    def __init__(
        self,
        qdrant_client: QdrantClient,
        xinference_url: Optional[str] = None,
        embedding_model: Optional[str] = None,
        collection_name: Optional[str] = None,
        provider: str = "xinference",
        api_key: Optional[str] = None,
        api_base_url: Optional[str] = None
    ):
        """
        初始化向量化服务
        
        Args:
            qdrant_client: Qdrant客户端
            xinference_url: Xinference服务地址
            embedding_model: Embedding模型名称
            collection_name: Qdrant集合名称
            provider: 服务提供商 (xinference, siliconflow, openai)
            api_key: API密钥（硅基流动/OpenAI需要）
            api_base_url: API基础地址
        """
        self.qdrant = qdrant_client
        self.provider = provider
        self.embedding_model = embedding_model or settings.xinference_embedding_model
        self.collection_name = collection_name or settings.qdrant_collection_name
        
        # 根据provider设置API地址
        if provider in ['siliconflow', 'openai']:
            self.api_base_url = api_base_url or "https://api.siliconflow.cn/v1"
            self.api_key = api_key or ""
            self.xinference_url = None
        else:
            self.xinference_url = xinference_url or settings.xinference_base_url
            self.api_base_url = None
            self.api_key = None
        
    async def ensure_collection_exists(self, vector_size: int = DEFAULT_VECTOR_SIZE) -> bool:
        """
        确保Qdrant集合存在，不存在则创建
        
        Args:
            vector_size: 向量维度
            
        Returns:
            bool: 是否成功
        """
        try:
            collections = self.qdrant.get_collections().collections
            collection_names = [col.name for col in collections]
            
            if self.collection_name not in collection_names:
                self.qdrant.create_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(
                        size=vector_size,
                        distance=Distance.COSINE
                    )
                )
                logger.info(f"创建Qdrant集合: {self.collection_name}, 向量维度: {vector_size}")
            
            return True
        except Exception as e:
            logger.error(f"确保集合存在失败: {e}")
            return False

    async def get_embedding(self, text: str, max_retries: int = 3) -> List[float]:
        """
        获取文本的向量表示
        
        Args:
            text: 输入文本
            max_retries: 最大重试次数
            
        Returns:
            List[float]: 向量
        """
        import urllib.request
        import ssl
        import json as json_module
        import time
        
        for attempt in range(max_retries):
            try:
                if self.provider in ['siliconflow', 'openai']:
                    # 硅基流动/OpenAI兼容API - 使用 urllib 避免代理问题
                    url = f"{self.api_base_url.rstrip('/')}/embeddings"
                    data = json_module.dumps({
                        "model": self.embedding_model,
                        "input": text,
                        "encoding_format": "float"
                    }).encode('utf-8')
                    
                    logger.debug(f"Embedding请求 - URL: {url}, Model: {self.embedding_model}")
                    logger.debug(f"API Key 长度: {len(self.api_key) if self.api_key else 0}")
                    
                    req = urllib.request.Request(url, data=data, headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json",
                        "User-Agent": "CampusKnowledge/1.0"
                    })
                    
                    ssl_context = ssl.create_default_context()
                    
                    with urllib.request.urlopen(req, timeout=60, context=ssl_context) as response:
                        result = json_module.loads(response.read().decode('utf-8'))
                        embedding = result["data"][0]["embedding"]
                        logger.debug(f"Embedding成功，维度: {len(embedding)}")
                        return embedding
                else:
                    # Xinference - 使用 urllib
                    url = f"{self.xinference_url.rstrip('/')}/v1/embeddings"
                    data = json_module.dumps({
                        "model": self.embedding_model,
                        "input": text
                    }).encode('utf-8')
                    
                    req = urllib.request.Request(url, data=data, headers={
                        "Content-Type": "application/json"
                    })
                    
                    with urllib.request.urlopen(req, timeout=30) as response:
                        result = json_module.loads(response.read().decode('utf-8'))
                        embedding = result["data"][0]["embedding"]
                        return embedding
                    
            except urllib.error.HTTPError as e:
                error_body = e.read().decode('utf-8') if e.fp else ''
                
                # 处理速率限制错误 (403 或 429)
                if e.code in [403, 429] and ('limit' in error_body.lower() or 'rate' in error_body.lower()):
                    wait_time = (attempt + 1) * 2  # 指数退避: 2, 4, 6 秒
                    logger.warning(f"API 速率限制，等待 {wait_time} 秒后重试 (尝试 {attempt + 1}/{max_retries})")
                    time.sleep(wait_time)
                    continue
                else:
                    logger.error(f"Embedding API 错误: HTTP {e.code} - Body: {error_body[:200]!r}")
                    raise
            except Exception as e:
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 1
                    logger.warning(f"Embedding 请求失败，等待 {wait_time} 秒后重试: {e!r}")
                    time.sleep(wait_time)
                    continue
                logger.error(f"获取embedding失败: {e!r}")
                raise
        
        raise Exception(f"Embedding 请求失败，已重试 {max_retries} 次")
    
    async def get_embeddings_batch(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """
        批量获取文本的向量表示
        
        Args:
            texts: 输入文本列表
            batch_size: 批次大小
            
        Returns:
            List[List[float]]: 向量列表
        """
        import urllib.request
        import ssl
        import json as json_module
        
        all_embeddings = []
        
        try:
            ssl_context = ssl.create_default_context()
            
            # 分批处理
            for i in range(0, len(texts), batch_size):
                batch = texts[i:i + batch_size]
                
                if self.provider in ['siliconflow', 'openai']:
                    # 硅基流动/OpenAI兼容API - 使用 urllib
                    url = f"{self.api_base_url.rstrip('/')}/embeddings"
                    data = json_module.dumps({
                        "model": self.embedding_model,
                        "input": batch,
                        "encoding_format": "float"
                    }).encode('utf-8')
                    
                    req = urllib.request.Request(url, data=data, headers={
                        "Authorization": f"Bearer {self.api_key}",
                        "Content-Type": "application/json"
                    })
                    
                    with urllib.request.urlopen(req, timeout=60, context=ssl_context) as response:
                        result = json_module.loads(response.read().decode('utf-8'))
                        embeddings = [item["embedding"] for item in result["data"]]
                        all_embeddings.extend(embeddings)
                else:
                    # Xinference - 使用 urllib
                    url = f"{self.xinference_url.rstrip('/')}/v1/embeddings"
                    data = json_module.dumps({
                        "model": self.embedding_model,
                        "input": batch
                    }).encode('utf-8')
                    
                    req = urllib.request.Request(url, data=data, headers={
                        "Content-Type": "application/json"
                    })
                    
                    with urllib.request.urlopen(req, timeout=60) as response:
                        result = json_module.loads(response.read().decode('utf-8'))
                        embeddings = [item["embedding"] for item in result["data"]]
                        all_embeddings.extend(embeddings)
                
                logger.debug(f"批量embedding进度: {len(all_embeddings)}/{len(texts)}")
            
            return all_embeddings
            
        except Exception as e:
            logger.error(f"批量获取embedding失败: {e}")
            raise
    
    async def index_document(
        self,
        doc_id: str,
        text: str,
        metadata: Dict[str, Any] = None
    ) -> bool:
        """
        为单个文档生成向量并存储到Qdrant
        
        Args:
            doc_id: 文档ID
            text: 文档文本
            metadata: 元数据
            
        Returns:
            bool: 是否成功
        """
        try:
            # 验证文本
            if not text or not text.strip():
                logger.warning(f"文档 {doc_id} 文本为空，跳过向量化")
                return False
            
            # 清理文本 - 移除过多的空白字符
            cleaned_text = ' '.join(text.split())
            
            # 检查文本长度（太短的文本可能没有意义）
            if len(cleaned_text) < 5:
                logger.warning(f"文档 {doc_id} 文本太短 ({len(cleaned_text)} 字符)，跳过向量化")
                return False
            
            # 确保集合存在
            await self.ensure_collection_exists()
            
            # 生成向量
            embedding = await self.get_embedding(cleaned_text)
            
            # 准备payload
            payload = metadata or {}
            payload['text'] = cleaned_text[:1000]  # 存储文本摘要
            payload['doc_id'] = doc_id
            
            # 使用文档ID的hash作为point_id
            point_id = abs(hash(doc_id)) % (2**63)
            
            # 存储到Qdrant
            self.qdrant.upsert(
                collection_name=self.collection_name,
                points=[
                    PointStruct(
                        id=point_id,
                        vector=embedding,
                        payload=payload
                    )
                ]
            )
            
            logger.info(f"文档向量化成功: {doc_id}")
            return True
            
        except Exception as e:
            logger.error(f"文档向量化失败 {doc_id}: {e!r}")
            # 记录更详细的错误信息
            err_str = str(e).lower()
            if "401" in err_str:
                logger.error(f"API 认证失败，请检查 API Key")
            elif "429" in err_str:
                logger.error(f"API 请求频率限制，请稍后重试")
            elif "timeout" in err_str:
                logger.error(f"API 请求超时")
            return False

    async def index_document_chunks(
        self,
        doc_id: str,
        chunks: List[str],
        metadata: Dict[str, Any] = None,
        progress_callback: callable = None
    ) -> Dict[str, int]:
        """
        为文档的多个分段生成向量并存储
        
        Args:
            doc_id: 文档ID
            chunks: 文本分段列表
            metadata: 元数据
            progress_callback: 进度回调函数
            
        Returns:
            Dict: 统计信息 {'success': int, 'failed': int, 'total': int}
        """
        stats = {'success': 0, 'failed': 0, 'total': len(chunks)}
        
        try:
            # 确保集合存在
            await self.ensure_collection_exists()
            
            # 批量生成向量
            embeddings = await self.get_embeddings_batch(chunks)
            
            # 准备points
            points = []
            base_payload = metadata or {}
            
            for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                payload = base_payload.copy()
                payload['text'] = chunk
                payload['doc_id'] = doc_id
                payload['chunk_index'] = i
                
                # 使用文档ID和chunk索引生成唯一ID
                point_id = abs(hash(f"{doc_id}_{i}")) % (2**63)
                
                points.append(
                    PointStruct(
                        id=point_id,
                        vector=embedding,
                        payload=payload
                    )
                )
                
                if progress_callback:
                    progress_callback(i + 1, len(chunks))
            
            # 批量存储到Qdrant
            self.qdrant.upsert(
                collection_name=self.collection_name,
                points=points
            )
            
            stats['success'] = len(points)
            logger.info(f"文档分段向量化成功: {doc_id}, {stats['success']} 个分段")
            
        except Exception as e:
            logger.error(f"文档分段向量化失败 {doc_id}: {e}")
            stats['failed'] = len(chunks)
        
        return stats
    
    async def search_similar(
        self,
        query: str,
        top_k: int = 10,
        filter_conditions: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """
        向量相似度搜索
        
        Args:
            query: 查询文本
            top_k: 返回数量
            filter_conditions: 过滤条件
            
        Returns:
            List[Dict]: 搜索结果
        """
        try:
            # 生成查询向量
            query_embedding = await self.get_embedding(query)
            
            # 构建过滤器
            qdrant_filter = None
            if filter_conditions:
                must_conditions = []
                for key, value in filter_conditions.items():
                    must_conditions.append(
                        FieldCondition(
                            key=key,
                            match=MatchValue(value=value)
                        )
                    )
                qdrant_filter = Filter(must=must_conditions)
            
            # 执行搜索
            results = self.qdrant.search(
                collection_name=self.collection_name,
                query_vector=query_embedding,
                limit=top_k,
                query_filter=qdrant_filter
            )
            
            # 格式化结果
            formatted_results = []
            for result in results:
                formatted_results.append({
                    'id': result.id,
                    'score': result.score,
                    'doc_id': result.payload.get('doc_id'),
                    'text': result.payload.get('text'),
                    'chunk_index': result.payload.get('chunk_index'),
                    'metadata': {k: v for k, v in result.payload.items() 
                                if k not in ['text', 'doc_id', 'chunk_index']}
                })
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"向量搜索失败: {e}")
            return []
    
    def delete_document_vectors(self, doc_id: str) -> bool:
        """
        删除文档的所有向量
        
        Args:
            doc_id: 文档ID
            
        Returns:
            bool: 是否成功
        """
        try:
            self.qdrant.delete(
                collection_name=self.collection_name,
                points_selector=Filter(
                    must=[
                        FieldCondition(
                            key="doc_id",
                            match=MatchValue(value=doc_id)
                        )
                    ]
                )
            )
            logger.info(f"删除文档向量成功: {doc_id}")
            return True
        except Exception as e:
            logger.error(f"删除文档向量失败 {doc_id}: {e}")
            return False


# 全局服务实例
_vectorization_service: Optional[VectorizationService] = None


async def get_vectorization_service(
    xinference_url: str = None,
    embedding_model: str = None,
    provider: str = "xinference",
    api_key: str = None,
    api_base_url: str = None
) -> VectorizationService:
    """
    获取向量化服务实例
    
    Args:
        xinference_url: Xinference服务地址
        embedding_model: Embedding模型名称
        provider: 服务提供商 (xinference, siliconflow, openai)
        api_key: API密钥（硅基流动/OpenAI需要）
        api_base_url: API基础地址
        
    Returns:
        VectorizationService: 服务实例
    """
    from app.qdrant_client import get_qdrant_client
    
    global _vectorization_service
    
    # 如果提供了自定义参数，创建新实例
    if xinference_url or embedding_model or provider != "xinference" or api_key:
        qdrant = get_qdrant_client()
        return VectorizationService(
            qdrant_client=qdrant,
            xinference_url=xinference_url,
            embedding_model=embedding_model,
            provider=provider,
            api_key=api_key,
            api_base_url=api_base_url
        )
    
    # 否则使用全局单例
    if _vectorization_service is None:
        qdrant = get_qdrant_client()
        _vectorization_service = VectorizationService(qdrant_client=qdrant)
    
    return _vectorization_service
