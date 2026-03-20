"""
答案结构化格式属性测试
Feature: campus-knowledge-agent, Property 18: 答案结构化格式

验证需求: 6.2

属性18: 答案结构化格式
对于任何生成的答案，必须符合定义的结构化格式
（包含content、sources、confidence、retrieval_method、timestamp字段）。
"""

import pytest
from datetime import datetime
from hypothesis import given, strategies as st, settings, HealthCheck
from unittest.mock import AsyncMock, MagicMock

from app.services.query_agent import QueryAgent, RetrievalMethod, Answer, Source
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
# 属性18测试：答案结构化格式
# ============================================================================

class TestAnswerStructureProperty:
    """
    Feature: campus-knowledge-agent, Property 18: 答案结构化格式
    
    验证对于任何生成的答案，都必须符合定义的结构化格式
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
    async def test_answer_has_all_required_fields(self, results, query):
        """
        属性18: 答案必须包含所有必需字段
        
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
        agent._search_knowledge_base = AsyncMock(return_value=results)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证所有必需字段存在
        required_fields = ['content', 'sources', 'confidence', 'retrieval_method', 'query', 'timestamp']
        for field in required_fields:
            assert hasattr(answer, field), f"答案必须有{field}字段"
    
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
    async def test_answer_field_types_are_correct(self, results, query):
        """
        属性18: 答案字段类型必须正确
        
        验证每个字段的类型符合规范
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
        
        # 验证字段类型
        assert isinstance(answer.content, str), "content必须是字符串"
        assert isinstance(answer.sources, list), "sources必须是列表"
        assert isinstance(answer.confidence, (int, float)), "confidence必须是数字"
        assert isinstance(answer.retrieval_method, RetrievalMethod), "retrieval_method必须是RetrievalMethod枚举"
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
    async def test_answer_to_dict_preserves_structure(self, results, query):
        """
        属性18: to_dict方法必须保留结构化格式
        
        验证Answer对象的to_dict方法返回包含所有字段的字典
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
        
        # 转换为字典
        answer_dict = answer.to_dict()
        
        # 验证字典包含所有必需字段
        required_keys = ['content', 'sources', 'confidence', 'retrieval_method', 'query', 'timestamp']
        for key in required_keys:
            assert key in answer_dict, f"to_dict结果必须包含{key}字段"
        
        # 验证字段值类型
        assert isinstance(answer_dict['content'], str)
        assert isinstance(answer_dict['sources'], list)
        assert isinstance(answer_dict['confidence'], (int, float))
        assert isinstance(answer_dict['retrieval_method'], str)
        assert isinstance(answer_dict['query'], str)
        assert isinstance(answer_dict['timestamp'], str)  # ISO格式字符串
    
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
    async def test_source_structure_is_consistent(self, results, query):
        """
        属性18: 来源对象结构必须一致
        
        验证每个Source对象都有一致的结构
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
        
        # 验证每个来源的结构
        for source in answer.sources:
            # 必需字段
            assert hasattr(source, 'type'), "Source必须有type字段"
            assert hasattr(source, 'title'), "Source必须有title字段"
            assert hasattr(source, 'url'), "Source必须有url字段"
            assert hasattr(source, 'snippet'), "Source必须有snippet字段"
            assert hasattr(source, 'relevance'), "Source必须有relevance字段"
            
            # 字段类型
            assert isinstance(source.type, str), "type必须是字符串"
            assert isinstance(source.title, str), "title必须是字符串"
            assert isinstance(source.url, str), "url必须是字符串"
            assert isinstance(source.snippet, str), "snippet必须是字符串"
            assert isinstance(source.relevance, (int, float)), "relevance必须是数字"
    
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
    async def test_source_to_dict_preserves_structure(self, results, query):
        """
        属性18: Source的to_dict方法必须保留结构
        
        验证Source对象的to_dict方法返回包含所有字段的字典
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
        
        # 验证每个来源的to_dict方法
        for source in answer.sources:
            source_dict = source.to_dict()
            
            # 验证字典包含所有必需字段
            required_keys = ['type', 'title', 'url', 'snippet', 'relevance']
            for key in required_keys:
                assert key in source_dict, f"Source的to_dict结果必须包含{key}字段"
            
            # 验证字段值类型
            assert isinstance(source_dict['type'], str)
            assert isinstance(source_dict['title'], str)
            assert isinstance(source_dict['url'], str)
            assert isinstance(source_dict['snippet'], str)
            assert isinstance(source_dict['relevance'], (int, float))


# ============================================================================
# 不同检索渠道的结构一致性测试
# ============================================================================

class TestAnswerStructureConsistency:
    """验证不同检索渠道生成的答案结构一致性"""
    
    @pytest.mark.asyncio
    @given(
        kb_results=st.lists(kb_search_result(), min_size=1, max_size=3),
        web_results=st.lists(web_search_result(), min_size=1, max_size=3),
        query=st.text(min_size=3, max_size=50)
    )
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    async def test_kb_and_web_answers_have_same_structure(self, kb_results, web_results, query):
        """
        属性18: 知识库和网络搜索答案结构必须一致
        
        验证不同检索渠道生成的答案具有相同的结构
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # 测试知识库答案
        agent._search_knowledge_base = AsyncMock(return_value=kb_results)
        kb_answer = await agent.answer_query(query)
        
        # 测试网络搜索答案
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=web_results)
        web_answer = await agent.answer_query(query)
        
        # 验证两种答案具有相同的字段
        kb_fields = set(vars(kb_answer).keys())
        web_fields = set(vars(web_answer).keys())
        
        assert kb_fields == web_fields, \
            f"知识库和网络搜索答案必须有相同的字段结构，差异: {kb_fields.symmetric_difference(web_fields)}"
    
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
    async def test_playwright_answer_has_same_structure(self, result, query):
        """
        属性18: Playwright答案结构必须与其他渠道一致
        
        验证Playwright生成的答案具有相同的结构
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock所有检索渠道
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=result)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证答案具有所有必需字段
        required_fields = ['content', 'sources', 'confidence', 'retrieval_method', 'query', 'timestamp']
        for field in required_fields:
            assert hasattr(answer, field), f"Playwright答案必须有{field}字段"


# ============================================================================
# 边缘情况测试
# ============================================================================

class TestAnswerStructureEdgeCases:
    """答案结构边缘情况测试"""
    
    @pytest.mark.asyncio
    async def test_empty_query_answer_has_valid_structure(self):
        """空查询的答案也必须有有效结构"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # 空查询
        answer = await agent.answer_query("")
        
        # 验证结构完整
        assert hasattr(answer, 'content')
        assert hasattr(answer, 'sources')
        assert hasattr(answer, 'confidence')
        assert hasattr(answer, 'retrieval_method')
        assert hasattr(answer, 'query')
        assert hasattr(answer, 'timestamp')
        
        # 验证可以转换为字典
        answer_dict = answer.to_dict()
        assert isinstance(answer_dict, dict)
    
    @pytest.mark.asyncio
    async def test_no_results_answer_has_valid_structure(self):
        """无结果的答案也必须有有效结构"""
        mock_retrieval = MagicMock(spec=RetrievalService)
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
        
        # 验证结构完整
        assert hasattr(answer, 'content')
        assert hasattr(answer, 'sources')
        assert hasattr(answer, 'confidence')
        assert hasattr(answer, 'retrieval_method')
        assert hasattr(answer, 'query')
        assert hasattr(answer, 'timestamp')
        
        # 验证可以转换为字典
        answer_dict = answer.to_dict()
        assert isinstance(answer_dict, dict)
    
    @pytest.mark.asyncio
    async def test_answer_structure_is_json_serializable(self):
        """答案结构必须可以JSON序列化"""
        import json
        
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
        
        # 转换为字典
        answer_dict = answer.to_dict()
        
        # 验证可以JSON序列化
        try:
            json_str = json.dumps(answer_dict, ensure_ascii=False)
            assert json_str, "答案必须可以JSON序列化"
            
            # 验证可以反序列化
            deserialized = json.loads(json_str)
            assert isinstance(deserialized, dict)
        except (TypeError, ValueError) as e:
            pytest.fail(f"答案结构无法JSON序列化: {e}")
