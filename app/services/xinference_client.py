"""
Xinference客户端服务
用于调用embedding和rerank模型
"""

import logging
from typing import List, Dict, Any, Optional
import httpx

from app.config import settings


logger = logging.getLogger(__name__)


class XinferenceClient:
    """
    Xinference客户端
    提供embedding和rerank功能
    """
    
    def __init__(
        self,
        base_url: Optional[str] = None,
        embedding_model: Optional[str] = None,
        rerank_model: Optional[str] = None,
        api_key: Optional[str] = None
    ):
        """
        初始化Xinference客户端
        
        Args:
            base_url: Xinference服务地址
            embedding_model: Embedding模型名称
            rerank_model: Rerank模型名称
            api_key: API密钥（如果需要）
        """
        self.base_url = base_url or settings.xinference_base_url
        self.embedding_model = embedding_model or settings.xinference_embedding_model
        self.rerank_model = rerank_model or settings.xinference_rerank_model
        self.api_key = api_key or settings.xinference_api_key
        
        # 创建HTTP客户端
        headers = {}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        
        self.client = httpx.AsyncClient(
            base_url=self.base_url,
            headers=headers,
            timeout=30.0
        )
    
    async def get_embedding(self, text: str) -> List[float]:
        """
        获取文本的向量表示
        
        Args:
            text: 输入文本
            
        Returns:
            List[float]: 向量表示
        """
        try:
            response = await self.client.post(
                f"/v1/embeddings",
                json={
                    "model": self.embedding_model,
                    "input": text
                }
            )
            response.raise_for_status()
            
            data = response.json()
            embedding = data["data"][0]["embedding"]
            
            return embedding
            
        except Exception as e:
            logger.error(f"获取embedding失败: {e}")
            raise
    
    async def get_embeddings_batch(self, texts: List[str]) -> List[List[float]]:
        """
        批量获取文本的向量表示
        
        Args:
            texts: 输入文本列表
            
        Returns:
            List[List[float]]: 向量表示列表
        """
        try:
            response = await self.client.post(
                f"/v1/embeddings",
                json={
                    "model": self.embedding_model,
                    "input": texts
                }
            )
            response.raise_for_status()
            
            data = response.json()
            embeddings = [item["embedding"] for item in data["data"]]
            
            return embeddings
            
        except Exception as e:
            logger.error(f"批量获取embedding失败: {e}")
            raise
    
    async def rerank(
        self,
        query: str,
        documents: List[str],
        top_k: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """
        对文档进行重排序
        
        Args:
            query: 查询文本
            documents: 文档列表
            top_k: 返回前k个结果
            
        Returns:
            List[Dict]: 重排序后的结果
            [
                {
                    'index': int,  # 原始索引
                    'score': float,  # 相关度分数
                    'document': str  # 文档内容
                }
            ]
        """
        try:
            response = await self.client.post(
                f"/v1/rerank",
                json={
                    "model": self.rerank_model,
                    "query": query,
                    "documents": documents,
                    "top_n": top_k or len(documents)
                }
            )
            response.raise_for_status()
            
            data = response.json()
            results = data["results"]
            
            return results
            
        except Exception as e:
            logger.error(f"Rerank失败: {e}")
            raise
    
    async def close(self):
        """关闭HTTP客户端"""
        await self.client.aclose()
    
    async def __aenter__(self):
        """异步上下文管理器入口"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """异步上下文管理器出口"""
        await self.close()


# 全局客户端实例（可选）
_xinference_client: Optional[XinferenceClient] = None


async def get_xinference_client() -> XinferenceClient:
    """
    获取全局Xinference客户端实例
    
    Returns:
        XinferenceClient: 客户端实例
    """
    global _xinference_client
    
    if _xinference_client is None:
        _xinference_client = XinferenceClient()
    
    return _xinference_client


async def close_xinference_client():
    """关闭全局Xinference客户端"""
    global _xinference_client
    
    if _xinference_client is not None:
        await _xinference_client.close()
        _xinference_client = None
