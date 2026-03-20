"""
答案生成属性测试
Feature: campus-knowledge-agent, Property 10: 有结果必生成答案

验证需求: 3.2, 3.4

属性10: 有结果必生成答案
对于任何检索渠道（知识库、网络搜索、Playwright）返回的非空结果，
Query Agent必须生成包含内容的答案对象。
"""

import pytest
from datetime import datetime
from hypothesis import given, strategies as st, settings, HealthCheck
from unittest.mock import AsyncMock, MagicMock

from app.services.query_agent import QueryAgent, RetrievalMethod
from app.services.retrieval import RetrievalService


# ============================================================================
# 测试策略：生成随机检索结果
# ============================================================================

@st.composite
def kb_search_result(draw):
    """生成知识库检索结果"""
    return {
        'title': draw(st.text(min_size=5, max_size=50)),
        'url': f"https://example.com/{draw(st.text(min_size=5, max_size=20))}",
        'snippet': draw(st.text(min_size=10, max_size=200)),
        'score': draw(st.floats(min_value=0.5, max_value=1.0)),
        'department': draw(st.sampled_from(['教务处', '学工处', '研究生院', '财务处'])),
        'content': draw(st.text(min_size=50, max_size=500))
    }


@st.composite
def web_search_result(draw):
    """生成网络搜索结果"""
    return {
        'title': draw(st.text(min_size=5, max_size=50)),
        'url': f"https://example.com/{draw(st.text(min_size=5, max_size=20))}",
        'snippet': draw(st.text(min_size=10, max_size=200)),
        'score': draw(st.floats(min_value=0.3, max_value=0.9))
    }


@st.composite
def playwright_result(draw):
    """生成Playwright操作结果"""
    return {
        'success': True,
        'url': f"https://example.com/{draw(st.text(min_size=5, max_size=20))}",
        'extracted_content': draw(st.text(min_size=50, max_size=500)),
        'operation_steps': [
            {
                'action': draw(st.sampled_from(['navigate', 'click', 'type', 'extract'])),
                'description': draw(st.text(min_size=10, max_size=50)),
                'timestamp': datetime.utcnow()
            }
            for _ in range(draw(st.integers(min_value=1, max_value=5)))
        ]
    }


# ============================================================================
# 属性10测试：有结果必生成答案
# ============================================================================

class TestAnswerGenerationProperty:
    """
    Feature: campus-knowledge-agent, Property 10: 有结果必生成答案
    
    验证对于任何检索渠道返回的非空结果，Query Agent必须生成包含内容的答案对象
    """
    
    @pytest.mark.asyncio
    @given(
        results=st.lists(kb_search_result(), min_size=1, max_size=5),
        query=st.text(min_size=3, max_size=50)
    )
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    async def test_kb_results_generate_answer(self, results, query):
        """
        属性10: 知识库返回非空结果时必须生成答案
        
        对于任何知识库检索返回的非空结果列表，
        Query Agent必须生成包含内容的答案对象
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent（不使用LLM，使用简单模板）
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None  # 不使用LLM
        )
        
        # Mock知识库检索返回结果
        agent._search_knowledge_base = AsyncMock(return_value=results)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证：必须生成答案对象
        assert answer is not None, "知识库有结果时必须生成答案对象"
        
        # 验证：答案必须有内容
        assert answer.content, "答案必须包含内容"
        assert len(answer.content) > 0, "答案内容不能为空"
        
        # 验证：答案必须包含来源
        assert answer.sources, "答案必须包含来源信息"
        assert len(answer.sources) > 0, "答案必须至少有一个来源"
        
        # 验证：检索方法应该是知识库
        assert answer.retrieval_method == RetrievalMethod.KNOWLEDGE_BASE
        
        # 验证：查询应该被保留
        assert answer.query == query
    
    @pytest.mark.asyncio
    @given(
        results=st.lists(web_search_result(), min_size=1, max_size=5),
        query=st.text(min_size=3, max_size=50)
    )
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    async def test_web_results_generate_answer(self, results, query):
        """
        属性10: 网络搜索返回非空结果时必须生成答案
        
        对于任何网络搜索返回的非空结果列表，
        Query Agent必须生成包含内容的答案对象
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock知识库检索返回空结果（触发降级）
        agent._search_knowledge_base = AsyncMock(return_value=[])
        
        # Mock网络搜索返回结果
        agent._search_web = AsyncMock(return_value=results)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证：必须生成答案对象
        assert answer is not None, "网络搜索有结果时必须生成答案对象"
        
        # 验证：答案必须有内容
        assert answer.content, "答案必须包含内容"
        assert len(answer.content) > 0, "答案内容不能为空"
        
        # 验证：答案必须包含来源
        assert answer.sources, "答案必须包含来源信息"
        assert len(answer.sources) > 0, "答案必须至少有一个来源"
        
        # 验证：检索方法应该是网络搜索
        assert answer.retrieval_method == RetrievalMethod.WEB_SEARCH
        
        # 验证：查询应该被保留
        assert answer.query == query
    
    @pytest.mark.asyncio
    @given(
        result=playwright_result(),
        query=st.text(min_size=3, max_size=50)
    )
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    async def test_playwright_result_generates_answer(self, result, query):
        """
        属性10: Playwright返回成功结果时必须生成答案
        
        对于任何Playwright操作返回的成功结果，
        Query Agent必须生成包含内容的答案对象
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock知识库和网络搜索返回空结果（触发降级到Playwright）
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        
        # Mock Playwright返回成功结果
        agent._automate_web_operation = AsyncMock(return_value=result)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证：必须生成答案对象
        assert answer is not None, "Playwright有结果时必须生成答案对象"
        
        # 验证：答案必须有内容
        assert answer.content, "答案必须包含内容"
        assert len(answer.content) > 0, "答案内容不能为空"
        
        # 验证：答案必须包含来源
        assert answer.sources, "答案必须包含来源信息"
        assert len(answer.sources) > 0, "答案必须至少有一个来源"
        
        # 验证：检索方法应该是Playwright
        assert answer.retrieval_method == RetrievalMethod.PLAYWRIGHT
        
        # 验证：查询应该被保留
        assert answer.query == query
    
    @pytest.mark.asyncio
    @given(
        kb_results=st.lists(kb_search_result(), min_size=1, max_size=3),
        query=st.text(min_size=3, max_size=50)
    )
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    async def test_answer_has_required_fields(self, kb_results, query):
        """
        属性10: 生成的答案必须包含所有必需字段
        
        验证生成的答案对象包含所有必需的字段：
        - content (内容)
        - sources (来源列表)
        - confidence (置信度)
        - retrieval_method (检索方法)
        - query (原始查询)
        - timestamp (时间戳)
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock知识库检索返回结果
        agent._search_knowledge_base = AsyncMock(return_value=kb_results)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证所有必需字段
        assert hasattr(answer, 'content'), "答案必须有content字段"
        assert hasattr(answer, 'sources'), "答案必须有sources字段"
        assert hasattr(answer, 'confidence'), "答案必须有confidence字段"
        assert hasattr(answer, 'retrieval_method'), "答案必须有retrieval_method字段"
        assert hasattr(answer, 'query'), "答案必须有query字段"
        assert hasattr(answer, 'timestamp'), "答案必须有timestamp字段"
        
        # 验证字段类型
        assert isinstance(answer.content, str), "content必须是字符串"
        assert isinstance(answer.sources, list), "sources必须是列表"
        assert isinstance(answer.confidence, (int, float)), "confidence必须是数字"
        assert isinstance(answer.retrieval_method, RetrievalMethod), "retrieval_method必须是枚举"
        assert isinstance(answer.query, str), "query必须是字符串"
        assert isinstance(answer.timestamp, datetime), "timestamp必须是datetime对象"
    
    @pytest.mark.asyncio
    @given(
        results=st.lists(kb_search_result(), min_size=1, max_size=5),
        query=st.text(min_size=3, max_size=50)
    )
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    async def test_answer_sources_match_results(self, results, query):
        """
        属性10: 答案来源必须来自检索结果
        
        验证生成的答案中的来源信息来自实际的检索结果
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock知识库检索返回结果
        agent._search_knowledge_base = AsyncMock(return_value=results)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证：来源数量不应超过结果数量
        assert len(answer.sources) <= len(results), "来源数量不应超过检索结果数量"
        
        # 验证：每个来源都应该有必需字段
        for source in answer.sources:
            assert source.type, "来源必须有type字段"
            assert source.title, "来源必须有title字段"
            assert source.url, "来源必须有url字段"
            # snippet可以为空，但必须存在
            assert hasattr(source, 'snippet'), "来源必须有snippet字段"
            assert hasattr(source, 'relevance'), "来源必须有relevance字段"
    
    @pytest.mark.asyncio
    @given(
        results=st.lists(kb_search_result(), min_size=1, max_size=5),
        query=st.text(min_size=3, max_size=50)
    )
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    async def test_answer_confidence_in_valid_range(self, results, query):
        """
        属性10: 答案置信度必须在有效范围内
        
        验证生成的答案置信度在0-1之间
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock知识库检索返回结果
        agent._search_knowledge_base = AsyncMock(return_value=results)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证：置信度在0-1之间
        assert 0.0 <= answer.confidence <= 1.0, f"置信度必须在0-1之间，实际值: {answer.confidence}"
    
    @pytest.mark.asyncio
    async def test_empty_results_no_answer_content(self):
        """
        属性10: 空结果时返回无答案响应
        
        验证当所有检索渠道都返回空结果时，
        系统返回明确的无答案响应（而不是崩溃）
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock所有检索渠道返回空结果
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 执行查询
        answer = await agent.answer_query("测试查询")
        
        # 验证：仍然返回答案对象（不是None）
        assert answer is not None, "即使无结果也应该返回答案对象"
        
        # 验证：答案有内容（无答案提示）
        assert answer.content, "无答案时应该有提示内容"
        
        # 验证：检索方法应该是NONE
        assert answer.retrieval_method == RetrievalMethod.NONE
        
        # 验证：置信度应该是0
        assert answer.confidence == 0.0


# ============================================================================
# 边缘情况测试
# ============================================================================

class TestAnswerGenerationEdgeCases:
    """答案生成边缘情况测试"""
    
    @pytest.mark.asyncio
    async def test_single_result_generates_answer(self):
        """单个结果也应该生成答案"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # 只有一个结果
        single_result = [{
            'title': '测试文档',
            'url': 'https://example.com/test',
            'snippet': '这是测试内容',
            'score': 0.8,
            'department': '教务处',
            'content': '完整的测试内容'
        }]
        
        agent._search_knowledge_base = AsyncMock(return_value=single_result)
        
        answer = await agent.answer_query("测试查询")
        
        assert answer is not None
        assert answer.content
        assert len(answer.sources) >= 1
    
    @pytest.mark.asyncio
    async def test_low_score_results_still_generate_answer(self):
        """低分结果也应该生成答案（只要非空）"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # 低分结果
        low_score_results = [{
            'title': '测试文档',
            'url': 'https://example.com/test',
            'snippet': '这是测试内容',
            'score': 0.3,  # 低于阈值
            'department': '教务处',
            'content': '完整的测试内容'
        }]
        
        agent._search_knowledge_base = AsyncMock(return_value=low_score_results)
        # 网络搜索返回空（不触发降级）
        agent._search_web = AsyncMock(return_value=[])
        
        answer = await agent.answer_query("测试查询")
        
        # 即使分数低，只要有结果就应该生成答案
        # （可能会降级到网络搜索，但最终应该有答案）
        assert answer is not None
        assert answer.content
