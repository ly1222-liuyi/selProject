"""
Query Agent基础测试
验证基本功能
"""

import pytest
from app.services.query_agent import QueryAgent, RetrievalMethod
from app.services.retrieval import RetrievalService
from app.services.knowledge_base import KnowledgeBaseService


@pytest.mark.asyncio
async def test_empty_database_returns_none(test_db_session):
    """测试空数据库应该返回NONE"""
    # 创建服务
    kb_service = KnowledgeBaseService(test_db_session)
    retrieval_service = RetrievalService(kb_service)
    agent = QueryAgent(retrieval_service, relevance_threshold=0.5)
    
    # 查询（数据库为空）
    answer = await agent.answer_query("测试查询")
    
    # 验证
    print(f"Retrieval method: {answer.retrieval_method}")
    print(f"Confidence: {answer.confidence}")
    print(f"Content: {answer.content[:100]}")
    
    assert answer.retrieval_method == RetrievalMethod.NONE
    assert answer.confidence == 0.0
