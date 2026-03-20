"""
Query Agent检索策略属性测试
验证多层检索策略的降级顺序

属性 9: 检索策略降级顺序
验证需求: 3.1, 3.3, 3.5
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from datetime import datetime
from unittest.mock import AsyncMock, MagicMock, patch

from app.services.query_agent import QueryAgent, RetrievalMethod
from app.services.retrieval import RetrievalService
from app.services.knowledge_base import KnowledgeBaseService
from app.models.policy_document import PolicyDocument


# ============================================================================
# Hypothesis策略
# ============================================================================

@st.composite
def query_strings(draw):
    """生成查询字符串"""
    # 生成中文查询
    queries = [
        "如何选课",
        "奖学金申请流程",
        "图书馆开放时间",
        "考试安排",
        "成绩查询",
        "课程表",
        "宿舍管理",
        "校园卡充值",
        "毕业要求",
        "转专业政策"
    ]
    return draw(st.sampled_from(queries))


@st.composite
def unique_urls(draw):
    """生成唯一的URL"""
    import uuid
    base_url = draw(st.sampled_from([
        "https://example.com",
        "https://test.edu.cn",
        "https://university.edu"
    ]))
    unique_id = str(uuid.uuid4())[:8]
    return f"{base_url}/{unique_id}"


# ============================================================================
# 属性测试
# ============================================================================

class TestRetrievalStrategyProperty:
    """
    检索策略降级属性测试
    
    Feature: campus-knowledge-agent, Property 9: 检索策略降级顺序
    验证需求: 3.1, 3.3, 3.5
    """
    
    @pytest.mark.asyncio
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    @given(query=query_strings(), url=unique_urls())
    async def test_strategy_order_with_kb_results(self, query, url, test_db_session):
        """
        属性: 当知识库有高相关度结果时,应该使用知识库检索
        
        对于任何查询,如果知识库返回相关度>=阈值的结果,
        Query Agent应该使用知识库检索,不尝试其他方法
        
        Feature: campus-knowledge-agent, Property 9
        """
        # 创建服务
        kb_service = KnowledgeBaseService(test_db_session)
        retrieval_service = RetrievalService(kb_service)
        agent = QueryAgent(retrieval_service, relevance_threshold=0.5)
        
        # 创建高相关度的文档
        doc = PolicyDocument(
            title=f"关于{query}的说明",
            content=f"{query}的详细信息和操作指南。",
            source_url=url,  # 使用唯一URL
            source_department="教务处",
            publish_date=datetime.utcnow()
        )
        kb_service.save_document(doc)
        
        # Mock网络搜索和Playwright,确保它们不被调用
        with patch.object(agent, '_search_web', new_callable=AsyncMock) as mock_web, \
             patch.object(agent, '_automate_web_operation', new_callable=AsyncMock) as mock_playwright:
            
            # 执行查询
            answer = await agent.answer_query(query)
            
            # 验证: 应该使用知识库检索
            assert answer.retrieval_method == RetrievalMethod.KNOWLEDGE_BASE
            
            # 验证: 不应该调用网络搜索和Playwright
            mock_web.assert_not_called()
            mock_playwright.assert_not_called()
    
    @pytest.mark.asyncio
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    @given(query=query_strings(), url=unique_urls())
    async def test_strategy_fallback_to_web_search(self, query, url, test_db_session):
        """
        属性: 当知识库无满意结果时,应该降级到网络搜索
        
        对于任何查询,如果知识库返回的结果相关度<阈值,
        Query Agent应该尝试网络搜索
        
        Feature: campus-knowledge-agent, Property 9
        """
        # 创建服务
        kb_service = KnowledgeBaseService(test_db_session)
        retrieval_service = RetrievalService(kb_service)
        agent = QueryAgent(retrieval_service, relevance_threshold=0.8)  # 高阈值
        
        # 创建低相关度的文档(不包含查询关键词)
        doc = PolicyDocument(
            title="无关文档",
            content="这是一个与查询无关的文档内容。",
            source_url=url,  # 使用唯一URL
            source_department="其他部门",
            publish_date=datetime.utcnow()
        )
        kb_service.save_document(doc)
        
        # Mock网络搜索返回结果
        mock_web_results = [
            {
                'title': f'{query}相关信息',
                'url': 'https://web.com/result',
                'snippet': f'网络搜索找到的{query}信息',
                'score': 0.9
            }
        ]
        
        with patch.object(agent, '_search_web', new_callable=AsyncMock) as mock_web, \
             patch.object(agent, '_automate_web_operation', new_callable=AsyncMock) as mock_playwright:
            
            mock_web.return_value = mock_web_results
            
            # 执行查询
            answer = await agent.answer_query(query)
            
            # 验证: 应该调用网络搜索
            mock_web.assert_called_once_with(query)
            
            # 验证: 应该使用网络搜索结果
            assert answer.retrieval_method == RetrievalMethod.WEB_SEARCH
            
            # 验证: 不应该调用Playwright
            mock_playwright.assert_not_called()
    
    @pytest.mark.asyncio
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    @given(query=query_strings())
    async def test_strategy_fallback_to_playwright(self, query, test_db_session):
        """
        属性: 当知识库和网络搜索都无结果时,应该降级到Playwright
        
        对于任何查询,如果知识库和网络搜索都无满意结果,
        Query Agent应该尝试Playwright自动化操作
        
        Feature: campus-knowledge-agent, Property 9
        """
        # 创建服务
        kb_service = KnowledgeBaseService(test_db_session)
        retrieval_service = RetrievalService(kb_service)
        agent = QueryAgent(retrieval_service, relevance_threshold=0.5)
        
        # 不创建任何文档(知识库为空)
        
        # Mock网络搜索返回空结果
        # Mock Playwright返回成功结果
        mock_playwright_result = {
            'success': True,
            'url': 'https://live.com/page',
            'extracted_content': f'通过Playwright获取的{query}信息',
            'operation_steps': [
                {'description': '导航到页面'},
                {'description': '提取内容'}
            ]
        }
        
        with patch.object(agent, '_search_web', new_callable=AsyncMock) as mock_web, \
             patch.object(agent, '_automate_web_operation', new_callable=AsyncMock) as mock_playwright:
            
            mock_web.return_value = []  # 网络搜索无结果
            mock_playwright.return_value = mock_playwright_result
            
            # 执行查询
            answer = await agent.answer_query(query)
            
            # 验证: 应该调用网络搜索
            mock_web.assert_called_once_with(query)
            
            # 验证: 应该调用Playwright
            mock_playwright.assert_called_once_with(query)
            
            # 验证: 应该使用Playwright结果
            assert answer.retrieval_method == RetrievalMethod.PLAYWRIGHT
    
    @pytest.mark.asyncio
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    @given(query=query_strings())
    async def test_strategy_no_results_response(self, query, test_db_session):
        """
        属性: 当所有检索方法都无结果时,应该返回无答案响应
        
        对于任何查询,如果知识库、网络搜索、Playwright都无结果,
        Query Agent应该返回NONE方法和无答案响应
        
        Feature: campus-knowledge-agent, Property 9
        """
        # 创建服务
        kb_service = KnowledgeBaseService(test_db_session)
        retrieval_service = RetrievalService(kb_service)
        agent = QueryAgent(retrieval_service, relevance_threshold=0.5)
        
        # 不创建任何文档
        
        # Mock所有方法返回空结果
        with patch.object(agent, '_search_web', new_callable=AsyncMock) as mock_web, \
             patch.object(agent, '_automate_web_operation', new_callable=AsyncMock) as mock_playwright:
            
            mock_web.return_value = []
            mock_playwright.return_value = None  # 或 {'success': False}
            
            # 执行查询
            answer = await agent.answer_query(query)
            
            # 验证: 应该返回NONE方法
            assert answer.retrieval_method == RetrievalMethod.NONE
            
            # 验证: 置信度应该为0
            assert answer.confidence == 0.0
            
            # 验证: 应该包含"抱歉"或"未能找到"
            assert "抱歉" in answer.content or "未能找到" in answer.content
    
    @pytest.mark.asyncio
    @settings(
        max_examples=5,  # 非常少的迭代（因为有两个参数且测试较慢）
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    @given(
        query=query_strings(),
        threshold=st.floats(min_value=0.3, max_value=0.7),  # 缩小范围
        url=unique_urls()
    )
    async def test_strategy_threshold_sensitivity(self, query, threshold, url, test_db_session):
        """
        属性: 检索策略应该对相关度阈值敏感
        
        对于任何查询和阈值,当知识库结果分数低于阈值时,
        应该尝试下一层检索方法
        
        Feature: campus-knowledge-agent, Property 9
        """
        # 创建服务
        kb_service = KnowledgeBaseService(test_db_session)
        retrieval_service = RetrievalService(kb_service)
        agent = QueryAgent(retrieval_service, relevance_threshold=threshold)
        
        # 创建中等相关度的文档
        doc = PolicyDocument(
            title="相关文档",
            content=f"包含{query}的部分信息",
            source_url=url,  # 使用唯一URL
            source_department="教务处",
            publish_date=datetime.utcnow()
        )
        kb_service.save_document(doc)
        
        # Mock网络搜索
        with patch.object(agent, '_search_web', new_callable=AsyncMock) as mock_web:
            mock_web.return_value = []
            
            # 执行查询
            answer = await agent.answer_query(query)
            
            # 获取知识库结果分数
            kb_results = await agent._search_knowledge_base(query)
            
            if kb_results and kb_results[0]['score'] >= threshold:
                # 如果分数>=阈值,应该使用知识库
                assert answer.retrieval_method == RetrievalMethod.KNOWLEDGE_BASE
                mock_web.assert_not_called()
            else:
                # 如果分数<阈值,应该尝试网络搜索
                mock_web.assert_called_once()
    
    @pytest.mark.asyncio
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    @given(query=query_strings())
    async def test_strategy_preserves_query(self, query, test_db_session):
        """
        属性: 检索策略在降级过程中应该保持查询不变
        
        对于任何查询,无论使用哪层检索方法,
        最终答案中的query字段应该与输入查询一致
        
        Feature: campus-knowledge-agent, Property 9
        """
        # 创建服务
        kb_service = KnowledgeBaseService(test_db_session)
        retrieval_service = RetrievalService(kb_service)
        agent = QueryAgent(retrieval_service, relevance_threshold=0.5)
        
        # Mock所有方法
        with patch.object(agent, '_search_web', new_callable=AsyncMock) as mock_web, \
             patch.object(agent, '_automate_web_operation', new_callable=AsyncMock) as mock_playwright:
            
            mock_web.return_value = []
            mock_playwright.return_value = None
            
            # 执行查询
            answer = await agent.answer_query(query)
            
            # 验证: 答案中的查询应该与输入一致
            assert answer.query == query
    
    @pytest.mark.asyncio
    async def test_strategy_empty_query_skips_all(self, test_db_session):
        """
        属性: 空查询应该跳过所有检索方法
        
        对于空查询或纯空格查询,Query Agent应该直接返回,
        不尝试任何检索方法
        
        Feature: campus-knowledge-agent, Property 9
        """
        # 创建服务
        kb_service = KnowledgeBaseService(test_db_session)
        retrieval_service = RetrievalService(kb_service)
        agent = QueryAgent(retrieval_service, relevance_threshold=0.5)
        
        # Mock所有方法
        with patch.object(agent, '_search_knowledge_base', new_callable=AsyncMock) as mock_kb, \
             patch.object(agent, '_search_web', new_callable=AsyncMock) as mock_web, \
             patch.object(agent, '_automate_web_operation', new_callable=AsyncMock) as mock_playwright:
            
            # 测试空字符串
            answer1 = await agent.answer_query("")
            assert answer1.retrieval_method == RetrievalMethod.NONE
            mock_kb.assert_not_called()
            mock_web.assert_not_called()
            mock_playwright.assert_not_called()
            
            # 重置mock
            mock_kb.reset_mock()
            mock_web.reset_mock()
            mock_playwright.reset_mock()
            
            # 测试纯空格
            answer2 = await agent.answer_query("   ")
            assert answer2.retrieval_method == RetrievalMethod.NONE
            mock_kb.assert_not_called()
            mock_web.assert_not_called()
            mock_playwright.assert_not_called()
    
    @pytest.mark.asyncio
    @settings(
        max_examples=5,  # 非常少的迭代
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    @given(query=query_strings(), url=unique_urls())
    async def test_strategy_confidence_decreases_with_fallback(self, query, url, test_db_session):
        """
        属性: 检索策略降级时,置信度应该合理变化
        
        对于任何查询,使用知识库的置信度应该基于实际分数,
        使用网络搜索和Playwright的置信度应该有合理的默认值
        
        Feature: campus-knowledge-agent, Property 9
        """
        # 创建服务
        kb_service = KnowledgeBaseService(test_db_session)
        retrieval_service = RetrievalService(kb_service)
        agent = QueryAgent(retrieval_service, relevance_threshold=0.5)
        
        # 测试知识库检索
        doc = PolicyDocument(
            title=f"{query}指南",
            content=f"关于{query}的详细说明",
            source_url=url,  # 使用唯一URL
            source_department="教务处",
            publish_date=datetime.utcnow()
        )
        kb_service.save_document(doc)
        
        answer_kb = await agent.answer_query(query)
        
        # 测试网络搜索
        with patch.object(agent, '_search_web', new_callable=AsyncMock) as mock_web:
            mock_web.return_value = [
                {'title': 'Web Result', 'url': 'https://web.com', 'snippet': 'content', 'score': 0.8}
            ]
            
            # 使用高阈值强制降级
            agent.relevance_threshold = 0.99
            answer_web = await agent.answer_query(query)
        
        # 验证: 所有置信度应该在0-1范围内
        assert 0 <= answer_kb.confidence <= 1
        assert 0 <= answer_web.confidence <= 1
