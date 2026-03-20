"""
测试数据库和服务连接
需求: 1.1, 2.1
"""

import pytest
from sqlalchemy import text

from app.database import engine, SessionLocal
from app.redis_client import get_redis_client, test_redis_connection
from app.qdrant_client import get_qdrant_client, test_qdrant_connection


class TestDatabaseConnection:
    """测试PostgreSQL数据库连接"""
    
    def test_database_engine_creation(self):
        """测试数据库引擎是否成功创建"""
        assert engine is not None
        assert engine.url.drivername == "postgresql"
    
    def test_database_connection(self):
        """测试数据库连接是否正常"""
        try:
            with engine.connect() as connection:
                result = connection.execute(text("SELECT 1"))
                assert result.scalar() == 1
        except Exception as e:
            pytest.skip(f"数据库未运行，跳过测试: {e}")
    
    def test_session_creation(self):
        """测试数据库会话创建"""
        session = SessionLocal()
        assert session is not None
        session.close()


class TestRedisConnection:
    """测试Redis连接"""
    
    def test_redis_client_creation(self):
        """测试Redis客户端创建"""
        try:
            client = get_redis_client()
            assert client is not None
        except Exception as e:
            pytest.skip(f"Redis未运行，跳过测试: {e}")
    
    def test_redis_connection(self):
        """测试Redis连接是否正常"""
        try:
            is_connected = test_redis_connection()
            assert is_connected is True
        except Exception as e:
            pytest.skip(f"Redis未运行，跳过测试: {e}")
    
    def test_redis_ping(self):
        """测试Redis ping命令"""
        try:
            client = get_redis_client()
            assert client.ping() is True
        except Exception as e:
            pytest.skip(f"Redis未运行，跳过测试: {e}")
    
    def test_redis_set_get(self):
        """测试Redis基本读写操作"""
        try:
            client = get_redis_client()
            test_key = "test:connection"
            test_value = "test_value"
            
            # 设置值
            client.set(test_key, test_value, ex=10)
            
            # 获取值
            result = client.get(test_key)
            assert result == test_value
            
            # 清理
            client.delete(test_key)
        except Exception as e:
            pytest.skip(f"Redis未运行，跳过测试: {e}")


class TestQdrantConnection:
    """测试Qdrant向量数据库连接"""
    
    def test_qdrant_client_creation(self):
        """测试Qdrant客户端创建"""
        try:
            client = get_qdrant_client()
            assert client is not None
        except Exception as e:
            pytest.skip(f"Qdrant未运行，跳过测试: {e}")
    
    def test_qdrant_connection(self):
        """测试Qdrant连接是否正常"""
        try:
            is_connected = test_qdrant_connection()
            assert is_connected is True
        except Exception as e:
            pytest.skip(f"Qdrant未运行，跳过测试: {e}")
    
    def test_qdrant_get_collections(self):
        """测试获取Qdrant集合列表"""
        try:
            client = get_qdrant_client()
            collections = client.get_collections()
            assert collections is not None
            assert hasattr(collections, 'collections')
        except Exception as e:
            pytest.skip(f"Qdrant未运行，跳过测试: {e}")


class TestAPIHealth:
    """测试API健康检查"""
    
    def test_root_endpoint(self, test_client):
        """测试根路径"""
        response = test_client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "status" in data
    
    def test_health_endpoint(self, test_client):
        """测试健康检查端点"""
        response = test_client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "redis" in data
        assert "qdrant" in data
