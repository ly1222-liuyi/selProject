"""
Redis客户端连接管理
"""

import redis
from typing import Optional

from app.config import settings

# 全局Redis客户端实例
_redis_client: Optional[redis.Redis] = None


def get_redis_client() -> redis.Redis:
    """
    获取Redis客户端实例（单例模式）
    """
    global _redis_client
    
    if _redis_client is None:
        _redis_client = redis.from_url(
            settings.redis_url,
            decode_responses=True,
            socket_connect_timeout=5,
            socket_timeout=5
        )
    
    return _redis_client


def close_redis_client() -> None:
    """
    关闭Redis客户端连接
    """
    global _redis_client
    
    if _redis_client is not None:
        _redis_client.close()
        _redis_client = None


def test_redis_connection() -> bool:
    """
    测试Redis连接是否正常
    
    Returns:
        bool: 连接正常返回True，否则返回False
    """
    try:
        client = get_redis_client()
        return client.ping()
    except Exception:
        return False
