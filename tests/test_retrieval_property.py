"""
检索结果排序和格式化属性测试
Feature: campus-knowledge-agent, Property 7: 检索结果排序正确性, Property 8: 检索结果格式完整性
验证需求: 2.2, 2.3, 2.5

使用Hypothesis进行基于属性的测试
"""

import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from typing import List
from datetime import datetime, timedelta
import uuid

from app.services.retrieval import RetrievalService
from app.services.knowledge_base import KnowledgeBaseService
from app.schemas.policy_document import PolicyDocumentCreate


# ============================================================================
# 测试fixtures
# ============================================================================

@pytest.fixture
def retrieval_service(test_db_session):
    """创建检索服务实例"""
    kb_service = KnowledgeBaseService(test_db_session)
    return RetrievalService(kb_service)


@pytest.fixture
def kb_service(test_db_session):
    """创建知识库服务实例"""
    return KnowledgeBaseService(test_db_session)


# ============================================================================
# 数据生成策略
# ============================================================================

@st.composite
def document_strategy(draw):
    """生成测试文档"""
    title = draw(st.text(min_size=5, max_size=50))
    content = draw(st.text(min_size=20, max_size=500))
    url = f"https://example.com/{uuid.uuid4()}"
    department = draw(st.sampled_from([
        "教务处", "学工处", "招生办", "就业中心", "图书馆", None
    ]))
    
    # 生成发布日期（过去一年内）
    days_ago = draw(st.integers(min_value=0, max_value=365))
    publish_date = datetime.utcnow() - timedelta(days=days_ago)
    
    return PolicyDocumentCreate(
        title=title,
        content=content,
        source_url=url,
        source_department=department,
        publish_date=publish_date
    )


# ============================================================================
# 属性测试 - 检索结果排序
# ============================================================================

class TestRetrievalResultRankingProperty:
    """
    测试检索结果排序正确性
    Feature: campus-knowledge-agent, Property 7: 检索结果排序正确性
    """
    
    @given(st.text(min_size=1, max_size=100))
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_search_returns_sorted_results(self, retrieval_service, kb_service, query):
        """
        属性 7: 检索结果排序正确性 - 结果按分数排序
        对于任何查询，检索结果应该按相关度分数降序排列
        
        验证需求: 2.2, 2.5
        """
        # 创建一些测试文档
        docs = [
            PolicyDocumentCreate(
                title=f"文档{i} {query[:10]}",
                content=f"这是关于{query[:10]}的内容" * (i + 1),
                source_url=f"https://example.com/doc{i}-{uuid.uuid4()}",
                source_department="教务处"
            )
            for i in range(3)
        ]
        
        for doc in docs:
            kb_service.save_document(doc)
        
        # 执行检索
        results = retrieval_service.search(query, top_k=10)
        
        # 验证结果按分数降序排列
        if len(results) > 1:
            for i in range(len(results) - 1):
                assert results[i]['score'] >= results[i + 1]['score'], \
                    f"结果应该按分数降序排列，但 {results[i]['score']} < {results[i + 1]['score']}"
    
    def test_rank_results_preserves_order_when_no_boost(self, retrieval_service):
        """
        属性 7: 检索结果排序正确性 - 不提升时保持顺序
        当不提升最近文档时，排序应该保持原有顺序
        
        验证需求: 2.2, 2.5
        """
        # 创建模拟结果
        results = [
            {'score': 0.9, 'document': None},
            {'score': 0.7, 'document': None},
            {'score': 0.5, 'document': None},
        ]
        
        # 不提升最近文档
        ranked = retrieval_service.rank_results(results, boost_recent=False)
        
        # 验证顺序不变
        assert ranked[0]['score'] == 0.9
        assert ranked[1]['score'] == 0.7
        assert ranked[2]['score'] == 0.5


class TestRetrievalResultFormatProperty:
    """
    测试检索结果格式完整性
    Feature: campus-knowledge-agent, Property 8: 检索结果格式完整性
    """
    
    @given(st.text(min_size=1, max_size=100))
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_search_results_have_required_fields(self, retrieval_service, kb_service, query):
        """
        属性 8: 检索结果格式完整性 - 必需字段
        对于任何查询，每个检索结果都应该包含所有必需字段
        
        验证需求: 2.3
        """
        # 创建测试文档
        doc = PolicyDocumentCreate(
            title=f"测试文档 {query[:10]}",
            content=f"这是关于{query[:10]}的详细内容",
            source_url=f"https://example.com/test-{uuid.uuid4()}",
            source_department="教务处"
        )
        kb_service.save_document(doc)
        
        # 执行检索
        results = retrieval_service.search(query, top_k=10)
        
        # 验证每个结果都有必需字段
        required_fields = ['document', 'score', 'title', 'url', 'snippet']
        
        for result in results:
            for field in required_fields:
                assert field in result, f"结果缺少必需字段: {field}"
            
            # 验证字段类型
            assert isinstance(result['score'], (int, float))
            assert isinstance(result['title'], str)
            assert isinstance(result['url'], str)
            assert isinstance(result['snippet'], str)
            
            # 验证分数范围
            assert 0 <= result['score'] <= 1, f"分数应该在0-1之间，但得到{result['score']}"


class TestRelevanceCalculation:
    """测试相关度计算"""
    
    def test_exact_keyword_match_high_score(self, retrieval_service, kb_service):
        """完全匹配关键词应该得到高分"""
        # 创建包含特定关键词的文档
        doc = PolicyDocumentCreate(
            title="选课系统使用指南",
            content="本文档详细介绍选课系统的使用方法和注意事项",
            source_url=f"https://example.com/test-{uuid.uuid4()}",
            source_department="教务处"
        )
        kb_service.save_document(doc)
        
        # 查询包含文档中的关键词
        results = retrieval_service.search("选课系统", top_k=10)
        
        # 应该找到文档且分数较高
        assert len(results) > 0
        assert results[0]['score'] > 0.5


class TestSnippetGeneration:
    """测试摘要生成"""
    
    def test_snippet_contains_keywords(self, retrieval_service):
        """摘要应该包含查询关键词"""
        content = "这是一篇关于选课的文档。选课系统提供了多种功能。学生可以通过选课系统进行课程选择。"
        keywords = ["选课", "系统"]
        
        snippet = retrieval_service._generate_snippet(content, keywords)
        
        # 摘要应该包含至少一个关键词
        assert any(kw in snippet for kw in keywords)
    
    def test_snippet_length_limit(self, retrieval_service):
        """摘要长度应该受限"""
        long_content = "这是一篇很长的文档。" * 100
        keywords = ["文档"]
        
        snippet = retrieval_service._generate_snippet(long_content, keywords, max_length=200)
        
        # 摘要长度不应超过限制
        assert len(snippet) <= 210  # 200 + "..." 的长度
    
    def test_short_content_returned_as_is(self, retrieval_service):
        """短内容应该原样返回"""
        short_content = "这是一篇短文档"
        keywords = ["文档"]
        
        snippet = retrieval_service._generate_snippet(short_content, keywords, max_length=200)
        
        # 短内容应该完整返回
        assert snippet == short_content


class TestSearchEdgeCases:
    """测试检索边缘情况"""
    
    def test_empty_query_returns_empty_results(self, retrieval_service):
        """空查询应该返回空结果"""
        results = retrieval_service.search("")
        assert results == []
    
    def test_whitespace_query_returns_empty_results(self, retrieval_service):
        """纯空格查询应该返回空结果"""
        results = retrieval_service.search("   ")
        assert results == []
    
    def test_no_documents_returns_empty_results(self, retrieval_service, kb_service):
        """没有匹配文档时应该返回空结果"""
        # 使用一个非常特殊的查询，不太可能匹配到任何文档
        unique_query = f"非常特殊的查询{uuid.uuid4()}"
        results = retrieval_service.search(unique_query)
        assert results == []
    
    def test_top_k_limits_results(self, retrieval_service, kb_service):
        """top_k应该限制返回结果数量"""
        # 创建多个文档
        for i in range(10):
            doc = PolicyDocumentCreate(
                title=f"测试文档{i}",
                content="这是测试内容",
                source_url=f"https://example.com/doc{i}-{uuid.uuid4()}",
                source_department="教务处"
            )
            kb_service.save_document(doc)
        
        # 限制返回3个结果
        results = retrieval_service.search("测试", top_k=3)
        
        # 结果数量不应超过top_k
        assert len(results) <= 3


class TestRelevanceScoreProperties:
    """测试相关度分数属性"""
    
    @given(st.text(min_size=1, max_size=100))
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_relevance_score_in_valid_range(self, retrieval_service, kb_service, query):
        """
        属性 7: 检索结果排序正确性 - 分数范围
        对于任何查询，相关度分数应该在0-1之间
        
        验证需求: 2.2
        """
        # 创建测试文档
        doc = PolicyDocumentCreate(
            title="测试文档",
            content="这是测试内容",
            source_url=f"https://example.com/test-{uuid.uuid4()}",
            source_department="教务处"
        )
        kb_service.save_document(doc)
        
        # 执行检索
        results = retrieval_service.search(query, top_k=10)
        
        # 验证所有分数在有效范围内
        for result in results:
            assert 0 <= result['score'] <= 1, \
                f"相关度分数应该在0-1之间，但得到{result['score']}"
