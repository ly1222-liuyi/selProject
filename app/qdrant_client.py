"""
Qdrant向量数据库客户端管理
使用 urllib 包装器避免 httpx 在 Windows 上的代理问题
"""

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from typing import Optional, List, Dict, Any
import os
import urllib.request
import json
import logging

from app.config import settings

logger = logging.getLogger(__name__)

# 全局Qdrant客户端实例
_qdrant_client: Optional['QdrantClientWrapper'] = None


class QdrantClientWrapper:
    """
    Qdrant 客户端包装器
    使用 urllib 直接调用 REST API，避免 httpx 代理问题
    """
    
    def __init__(self, host: str, port: int):
        self.base_url = f"http://{host}:{port}"
        self.timeout = 30
    
    def _request(self, method: str, path: str, data: dict = None) -> dict:
        """发送 HTTP 请求"""
        url = f"{self.base_url}{path}"
        
        if data:
            body = json.dumps(data).encode('utf-8')
        else:
            body = None
        
        req = urllib.request.Request(url, data=body, method=method)
        req.add_header('Content-Type', 'application/json')
        
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as response:
                return json.loads(response.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            error_body = e.read().decode('utf-8') if e.fp else ''
            logger.error(f"Qdrant API error: {e.code} - {error_body}")
            raise
    
    def get_collections(self):
        """获取所有集合"""
        result = self._request('GET', '/collections')
        
        # 返回一个模拟的响应对象
        class CollectionsResponse:
            def __init__(self, data):
                self.collections = [
                    type('Collection', (), {'name': c['name']})()
                    for c in data.get('result', {}).get('collections', [])
                ]
        
        return CollectionsResponse(result)
    
    def get_collection(self, collection_name: str):
        """获取集合详情"""
        result = self._request('GET', f'/collections/{collection_name}')
        
        # 返回一个模拟的响应对象
        class CollectionInfo:
            def __init__(self, data):
                result_data = data.get('result', {})
                self.points_count = result_data.get('points_count', 0)
                self.vectors_count = result_data.get('vectors_count', 0)
                self.status = result_data.get('status', 'unknown')
                self.config = result_data.get('config', {})
        
        return CollectionInfo(result)
    
    def create_collection(self, collection_name: str, vectors_config: VectorParams):
        """创建集合"""
        data = {
            "vectors": {
                "size": vectors_config.size,
                "distance": vectors_config.distance.value if hasattr(vectors_config.distance, 'value') else str(vectors_config.distance)
            }
        }
        return self._request('PUT', f'/collections/{collection_name}', data)
    
    def upsert(self, collection_name: str, points: List[PointStruct]):
        """插入或更新点"""
        points_data = []
        for point in points:
            point_dict = {
                "id": point.id,
                "vector": point.vector,
                "payload": point.payload
            }
            points_data.append(point_dict)
        
        data = {"points": points_data}
        return self._request('PUT', f'/collections/{collection_name}/points', data)
    
    def search(self, collection_name: str, query_vector: List[float], limit: int = 10, query_filter=None):
        """搜索相似向量"""
        data = {
            "vector": query_vector,
            "limit": limit,
            "with_payload": True
        }
        
        if query_filter:
            # 转换过滤器格式
            filter_data = {"must": []}
            if hasattr(query_filter, 'must') and query_filter.must:
                for condition in query_filter.must:
                    if hasattr(condition, 'key') and hasattr(condition, 'match'):
                        filter_data["must"].append({
                            "key": condition.key,
                            "match": {"value": condition.match.value}
                        })
            data["filter"] = filter_data
        
        result = self._request('POST', f'/collections/{collection_name}/points/search', data)
        
        # 转换结果格式
        class SearchResult:
            def __init__(self, item):
                self.id = item.get('id')
                self.score = item.get('score')
                self.payload = item.get('payload', {})
        
        return [SearchResult(item) for item in result.get('result', [])]
    
    def delete(self, collection_name: str, points_selector):
        """删除点"""
        # 转换过滤器格式
        filter_data = {"must": []}
        if hasattr(points_selector, 'must') and points_selector.must:
            for condition in points_selector.must:
                if hasattr(condition, 'key') and hasattr(condition, 'match'):
                    filter_data["must"].append({
                        "key": condition.key,
                        "match": {"value": condition.match.value}
                    })
        
        data = {"filter": filter_data}
        return self._request('POST', f'/collections/{collection_name}/points/delete', data)
    
    def close(self):
        """关闭连接（无操作，因为使用 urllib）"""
        pass


def get_qdrant_client() -> QdrantClientWrapper:
    """
    获取Qdrant客户端实例（单例模式）
    使用自定义包装器避免 httpx 代理问题
    """
    global _qdrant_client
    
    if _qdrant_client is None:
        _qdrant_client = QdrantClientWrapper(
            host=settings.qdrant_host,
            port=settings.qdrant_port
        )
    
    return _qdrant_client


def close_qdrant_client() -> None:
    """
    关闭Qdrant客户端连接
    """
    global _qdrant_client
    
    if _qdrant_client is not None:
        _qdrant_client.close()
        _qdrant_client = None


def init_qdrant_collection(vector_size: int = 1024) -> None:
    """
    初始化Qdrant集合
    如果集合不存在则创建
    
    Args:
        vector_size: 向量维度，默认1024（BGE-large-zh-v1.5的维度）
    """
    client = get_qdrant_client()
    
    # 检查集合是否存在
    collections = client.get_collections().collections
    collection_names = [col.name for col in collections]
    
    if settings.qdrant_collection_name not in collection_names:
        # 创建集合
        client.create_collection(
            collection_name=settings.qdrant_collection_name,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE
            )
        )


def test_qdrant_connection() -> bool:
    """
    测试Qdrant连接是否正常
    
    Returns:
        bool: 连接正常返回True，否则返回False
    """
    try:
        client = get_qdrant_client()
        # 尝试获取集合列表
        client.get_collections()
        return True
    except Exception:
        return False
