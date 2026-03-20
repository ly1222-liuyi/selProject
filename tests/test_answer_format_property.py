"""
答案格式属性测试
Feature: campus-knowledge-agent, Property 11: 答案来源标注完整性

验证需求: 3.6, 6.3, 6.4

属性11: 答案来源标注完整性
对于任何生成的答案，无论来自哪个检索渠道，
都必须在答案中包含信息来源标注（来源类型、URL、标题等）。
"""

import pytest
from datetime import datetime
from hypothesis import given, strategies as st, settings, HealthCheck
from unittest.mock import AsyncMock, MagicMock

from app.services.query_agent import QueryAgent, RetrievalMethod, Source, Answer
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
                'action': 'navigate',
                'description': draw(st.text(min_size=10, max_size=50)),
                'timestamp': datetime.utcnow()
            }
        ]
    }


# ============================================================================
# 属性11测试：答案来源标注完整性
# ============================================================================

class TestAnswerSourceAnnotationProperty:
    """
    Feature: campus-knowledge-agent, Property 11: 答案来源标注完整性
    
    验证对于任何生成的答案，都必须包含完整的信息来源标注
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
    async def test_kb_answer_has_source_annotations(self, results, query):
        """
        属性11: 知识库答案必须包含来源标注
        
        对于任何知识库检索生成的答案，
        必须包含来源类型、URL、标题等信息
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
        
        # 验证：答案必须有来源
        assert answer.sources, "答案必须包含来源信息"
        assert len(answer.sources) > 0, "答案必须至少有一个来源"
        
        # 验证：每个来源必须有必需字段
        for source in answer.sources:
            assert source.type, f"来源必须有type字段，实际: {source.type}"
            assert source.title, f"来源必须有title字段，实际: {source.title}"
            assert source.url, f"来源必须有url字段，实际: {source.url}"
            
            # 验证type是有效值
            assert source.type in ['document', 'web', 'live_operation'], \
                f"来源类型必须是有效值，实际: {source.type}"
    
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
    async def test_web_answer_has_source_annotations(self, results, query):
        """
        属性11: 网络搜索答案必须包含来源标注
        
        对于任何网络搜索生成的答案，
        必须包含来源类型、URL、标题等信息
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
        
        # 验证：答案必须有来源
        assert answer.sources, "网络搜索答案必须包含来源信息"
        assert len(answer.sources) > 0, "网络搜索答案必须至少有一个来源"
        
        # 验证：每个来源必须有必需字段
        for source in answer.sources:
            assert source.type == 'web', f"网络搜索来源类型必须是web，实际: {source.type}"
            assert source.title, f"来源必须有title字段"
            assert source.url, f"来源必须有url字段"
    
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
    async def test_playwright_answer_has_source_annotations(self, result, query):
        """
        属性11: Playwright答案必须包含来源标注
        
        对于任何Playwright操作生成的答案，
        必须包含来源类型、URL、标题等信息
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
        
        # 验证：答案必须有来源
        assert answer.sources, "Playwright答案必须包含来源信息"
        assert len(answer.sources) > 0, "Playwright答案必须至少有一个来源"
        
        # 验证：每个来源必须有必需字段
        for source in answer.sources:
            assert source.type == 'live_operation', \
                f"Playwright来源类型必须是live_operation，实际: {source.type}"
            assert source.title, f"来源必须有title字段"
            assert source.url, f"来源必须有url字段"
    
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
    async def test_formatted_answer_includes_sources(self, results, query):
        """
        属性11: 格式化答案必须包含来源信息
        
        验证format_answer方法生成的字符串包含来源信息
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
        
        # 格式化答案
        formatted = agent.format_answer(answer)
        
        # 验证：格式化字符串必须包含来源信息
        assert "【信息来源】" in formatted or "来源" in formatted.lower(), \
            "格式化答案必须包含来源标题"
        
        # 验证：格式化字符串必须包含来源的关键信息
        for source in answer.sources:
            # 至少应该包含标题或URL
            assert source.title in formatted or source.url in formatted, \
                f"格式化答案必须包含来源信息: {source.title} 或 {source.url}"
    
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
    async def test_source_has_relevance_score(self, results, query):
        """
        属性11: 来源必须包含相关度信息
        
        验证每个来源都有相关度评分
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
        
        # 验证：每个来源必须有相关度
        for source in answer.sources:
            assert hasattr(source, 'relevance'), "来源必须有relevance字段"
            assert isinstance(source.relevance, (int, float)), \
                f"相关度必须是数字，实际类型: {type(source.relevance)}"
            assert 0.0 <= source.relevance <= 1.0, \
                f"相关度必须在0-1之间，实际值: {source.relevance}"


# ============================================================================
# 来源标注格式测试
# ============================================================================

class TestSourceAnnotationFormat:
    """来源标注格式测试"""
    
    @pytest.mark.asyncio
    async def test_source_type_is_correct_for_kb(self):
        """知识库来源类型必须是document"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        kb_results = [{
            'title': '测试文档',
            'url': 'https://example.com/test',
            'snippet': '测试内容',
            'score': 0.8,
            'department': '教务处',
            'content': '完整内容'
        }]
        
        agent._search_knowledge_base = AsyncMock(return_value=kb_results)
        
        answer = await agent.answer_query("测试查询")
        
        # 验证来源类型
        assert all(source.type == 'document' for source in answer.sources), \
            "知识库来源类型必须是document"
    
    @pytest.mark.asyncio
    async def test_source_url_is_valid(self):
        """来源URL必须是有效的URL格式"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        kb_results = [{
            'title': '测试文档',
            'url': 'https://example.com/test',
            'snippet': '测试内容',
            'score': 0.8,
            'department': '教务处',
            'content': '完整内容'
        }]
        
        agent._search_knowledge_base = AsyncMock(return_value=kb_results)
        
        answer = await agent.answer_query("测试查询")
        
        # 验证URL格式
        for source in answer.sources:
            assert source.url, "来源必须有URL"
            # 简单验证URL格式（包含http或https）
            assert source.url.startswith('http://') or source.url.startswith('https://'), \
                f"URL必须是有效格式，实际: {source.url}"
    
    @pytest.mark.asyncio
    async def test_source_snippet_provides_context(self):
        """来源摘要必须提供上下文信息"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        kb_results = [{
            'title': '测试文档',
            'url': 'https://example.com/test',
            'snippet': '这是一段测试摘要，提供了文档的上下文信息',
            'score': 0.8,
            'department': '教务处',
            'content': '完整内容'
        }]
        
        agent._search_knowledge_base = AsyncMock(return_value=kb_results)
        
        answer = await agent.answer_query("测试查询")
        
        # 验证摘要存在
        for source in answer.sources:
            assert hasattr(source, 'snippet'), "来源必须有snippet字段"
            # snippet可以为空，但字段必须存在
    
    @pytest.mark.asyncio
    async def test_multiple_sources_all_annotated(self):
        """多个来源都必须有完整标注"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # 多个结果
        kb_results = [
            {
                'title': f'测试文档{i}',
                'url': f'https://example.com/test{i}',
                'snippet': f'测试内容{i}',
                'score': 0.8 - i * 0.1,
                'department': '教务处',
                'content': f'完整内容{i}'
            }
            for i in range(3)
        ]
        
        agent._search_knowledge_base = AsyncMock(return_value=kb_results)
        
        answer = await agent.answer_query("测试查询")
        
        # 验证所有来源都有完整标注
        assert len(answer.sources) > 0, "必须有来源"
        
        for i, source in enumerate(answer.sources):
            assert source.type, f"来源{i}必须有type"
            assert source.title, f"来源{i}必须有title"
            assert source.url, f"来源{i}必须有url"
            assert hasattr(source, 'snippet'), f"来源{i}必须有snippet字段"
            assert hasattr(source, 'relevance'), f"来源{i}必须有relevance字段"
    
    @pytest.mark.asyncio
    async def test_formatted_answer_structure(self):
        """格式化答案必须有清晰的结构"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        kb_results = [{
            'title': '测试文档',
            'url': 'https://example.com/test',
            'snippet': '测试内容',
            'score': 0.8,
            'department': '教务处',
            'content': '完整内容'
        }]
        
        agent._search_knowledge_base = AsyncMock(return_value=kb_results)
        
        answer = await agent.answer_query("测试查询")
        formatted = agent.format_answer(answer)
        
        # 验证格式化答案的结构
        assert "【回答】" in formatted or "回答" in formatted, "必须有回答部分"
        assert "【信息来源】" in formatted or "来源" in formatted, "必须有来源部分"
        assert "【检索方式】" in formatted or "检索" in formatted, "必须有检索方式"
        assert "【置信度】" in formatted or "置信度" in formatted, "必须有置信度"
