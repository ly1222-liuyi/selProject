"""
API集成测试
测试端到端的API流程
"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime

from app.main import app
from app.database import get_db
from app.models.policy_document import PolicyDocument
from app.models.crawler_task import CrawlerTask


@pytest.fixture
def client():
    """创建测试客户端"""
    return TestClient(app)


@pytest.fixture
def sample_document(test_db_session):
    """创建示例文档"""
    doc = PolicyDocument(
        title="测试政策文档",
        content="这是一个测试政策文档的内容",
        summary="测试摘要",
        source_url="http://example.com/policy1",
        source_department="测试学院",
        publish_date=datetime.now(),
        crawl_date=datetime.now(),
        status="active"
    )
    test_db_session.add(doc)
    test_db_session.commit()
    test_db_session.refresh(doc)
    return doc


@pytest.fixture
def sample_crawler_task(test_db_session):
    """创建示例爬虫任务"""
    task = CrawlerTask(
        name="测试爬虫任务",
        target_url="http://example.com",
        schedule="0 0 * * *",
        status="active"
    )
    test_db_session.add(task)
    test_db_session.commit()
    test_db_session.refresh(task)
    return task


class TestHealthCheck:
    """测试健康检查端点"""
    
    def test_root_endpoint(self, client):
        """测试根路径"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "status" in data
        assert data["status"] == "running"
    
    def test_health_endpoint(self, client):
        """测试健康检查端点"""
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert data["status"] == "healthy"
    
    def test_monitoring_health_endpoint(self, client):
        """测试监控健康检查端点"""
        response = client.get("/api/monitoring/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "timestamp" in data


class TestQueryAPI:
    """测试查询API"""
    
    def test_answer_query_endpoint(self, client):
        """测试查询答案端点"""
        response = client.post(
            "/api/query/answer",
            json={
                "query": "如何申请奖学金",
                "user_id": "test_user"
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "content" in data
        assert "sources" in data
        assert "confidence" in data
        assert "retrieval_method" in data
        assert "timestamp" in data
    
    def test_answer_query_empty_query(self, client):
        """测试空查询"""
        response = client.post(
            "/api/query/answer",
            json={
                "query": "",
                "user_id": "test_user"
            }
        )
        # 应该返回200，但答案表明无法处理空查询
        assert response.status_code == 200


class TestRetrievalAPI:
    """测试检索API"""
    
    def test_search_endpoint(self, client, sample_document):
        """测试搜索端点"""
        response = client.post(
            "/api/retrieval/search",
            json={
                "query": "测试政策",
                "top_k": 5,
                "use_vector": False,
                "use_rerank": False
            }
        )
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert isinstance(data["results"], list)
    
    def test_analyze_endpoint(self, client):
        """测试查询分析端点"""
        response = client.get(
            "/api/retrieval/analyze",
            params={"query": "计算机学院的选课时间"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "keywords" in data
        assert isinstance(data["keywords"], list)


class TestCrawlerAPI:
    """测试爬虫API"""
    
    def test_list_tasks_endpoint(self, client, sample_crawler_task):
        """测试列出爬虫任务端点"""
        response = client.get("/api/crawler/tasks")
        assert response.status_code == 200
        data = response.json()
        assert "tasks" in data
        assert isinstance(data["tasks"], list)
    
    def test_get_task_status_endpoint(self, client, sample_crawler_task):
        """测试获取任务状态端点"""
        response = client.get(f"/api/crawler/tasks/{sample_crawler_task.id}/status")
        assert response.status_code == 200
        data = response.json()
        assert "task_id" in data
        assert "status" in data
        assert data["status"] == "active"
    
    def test_trigger_task_endpoint(self, client, sample_crawler_task):
        """测试触发任务端点"""
        response = client.post(f"/api/crawler/tasks/{sample_crawler_task.id}/trigger")
        assert response.status_code == 200
        data = response.json()
        assert "message" in data
        assert "task_id" in data


class TestMonitoringAPI:
    """测试监控API"""
    
    def test_query_logs_endpoint(self, client):
        """测试查询日志端点"""
        response = client.get(
            "/api/monitoring/logs",
            params={"limit": 10}
        )
        assert response.status_code == 200
        data = response.json()
        assert "logs" in data
        assert "total" in data
        assert isinstance(data["logs"], list)
    
    def test_get_alerts_endpoint(self, client):
        """测试获取告警端点"""
        response = client.get("/api/monitoring/alerts")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
    
    def test_get_metrics_endpoint(self, client):
        """测试获取指标端点"""
        response = client.get("/api/monitoring/metrics")
        assert response.status_code == 200
        data = response.json()
        assert "prometheus_metrics" in data
        assert "active_alerts" in data
        assert "total_alerts" in data
    
    def test_prometheus_metrics_endpoint(self, client):
        """测试Prometheus指标端点"""
        response = client.get("/api/monitoring/metrics/prometheus")
        assert response.status_code == 200
        assert response.headers["content-type"] == "text/plain; charset=utf-8"


class TestEndToEndFlow:
    """测试端到端流程"""
    
    def test_query_to_answer_flow(self, client, sample_document):
        """测试从查询到答案的完整流程"""
        # 1. 提交查询
        query_response = client.post(
            "/api/query/answer",
            json={
                "query": "测试政策",
                "user_id": "test_user"
            }
        )
        assert query_response.status_code == 200
        answer_data = query_response.json()
        
        # 2. 验证答案结构
        assert "content" in answer_data
        assert "sources" in answer_data
        assert "retrieval_method" in answer_data
        
        # 3. 检查日志是否记录
        logs_response = client.get(
            "/api/monitoring/logs",
            params={"log_type": "query", "limit": 10}
        )
        assert logs_response.status_code == 200
    
    def test_crawler_task_flow(self, client, sample_crawler_task):
        """测试爬虫任务的完整流程"""
        # 1. 列出任务
        list_response = client.get("/api/crawler/tasks")
        assert list_response.status_code == 200
        tasks = list_response.json()["tasks"]
        assert len(tasks) > 0
        
        # 2. 获取任务状态
        task_id = sample_crawler_task.id
        status_response = client.get(f"/api/crawler/tasks/{task_id}/status")
        assert status_response.status_code == 200
        status_data = status_response.json()
        assert status_data["status"] == "active"
        
        # 3. 触发任务
        trigger_response = client.post(f"/api/crawler/tasks/{task_id}/trigger")
        assert trigger_response.status_code == 200
    
    def test_monitoring_flow(self, client):
        """测试监控的完整流程"""
        # 1. 查询日志
        logs_response = client.get("/api/monitoring/logs")
        assert logs_response.status_code == 200
        
        # 2. 获取告警
        alerts_response = client.get("/api/monitoring/alerts")
        assert alerts_response.status_code == 200
        
        # 3. 获取指标
        metrics_response = client.get("/api/monitoring/metrics")
        assert metrics_response.status_code == 200
        
        # 4. 健康检查
        health_response = client.get("/api/monitoring/health")
        assert health_response.status_code == 200


class TestErrorHandling:
    """测试错误处理"""
    
    def test_invalid_task_id(self, client):
        """测试无效的任务ID"""
        response = client.get("/api/crawler/tasks/invalid-id/status")
        assert response.status_code in [400, 404, 422]
    
    def test_invalid_query_format(self, client):
        """测试无效的查询格式"""
        response = client.post(
            "/api/query/answer",
            json={"invalid": "data"}
        )
        assert response.status_code == 422
    
    def test_invalid_search_params(self, client):
        """测试无效的搜索参数"""
        response = client.post(
            "/api/retrieval/search",
            json={
                "query": "test",
                "top_k": -1  # 无效的top_k
            }
        )
        assert response.status_code == 422


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
