"""
输入接受性属性测试
Feature: campus-knowledge-agent, Property 17: 自然语言输入接受性

验证需求: 6.1

属性17: 自然语言输入接受性
对于任何字符串形式的用户输入，Query Agent应该能够接受并处理，
不应该因为输入格式而拒绝查询。
"""

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck
from unittest.mock import AsyncMock, MagicMock

from app.services.query_agent import QueryAgent, RetrievalMethod
from app.services.retrieval import RetrievalService


# ============================================================================
# 测试策略：生成各种类型的输入
# ============================================================================

# 生成各种自然语言输入
natural_language_queries = st.one_of(
    st.text(min_size=1, max_size=200),  # 任意文本
    st.from_regex(r'[a-zA-Z0-9\u4e00-\u9fa5\s]{1,100}', fullmatch=True),  # 中英文混合
    st.just("如何申请奖学金？"),  # 常见问题
    st.just("选课系统在哪里"),  # 无标点
    st.just("!!!"),  # 只有标点
    st.just("   "),  # 只有空格
    st.just(""),  # 空字符串
)


# ============================================================================
# 属性17测试：自然语言输入接受性
# ============================================================================

class TestInputAcceptanceProperty:
    """
    Feature: campus-knowledge-agent, Property 17: 自然语言输入接受性
    
    验证对于任何字符串形式的用户输入，Query Agent都能接受并处理
    """
    
    @pytest.mark.asyncio
    @given(query=st.text(min_size=0, max_size=200))
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    async def test_accepts_any_string_input(self, query):
        """
        属性17: 接受任意字符串输入
        
        对于任何字符串输入（包括空字符串、特殊字符等），
        Query Agent必须能够接受并返回答案对象，不应该抛出异常
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock检索服务（返回空结果）
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 执行查询 - 不应该抛出异常
        try:
            answer = await agent.answer_query(query)
            
            # 验证：必须返回答案对象
            assert answer is not None, "必须返回答案对象，即使输入为空或无效"
            
            # 验证：答案对象必须有基本结构
            assert hasattr(answer, 'content'), "答案必须有content字段"
            assert hasattr(answer, 'sources'), "答案必须有sources字段"
            assert hasattr(answer, 'confidence'), "答案必须有confidence字段"
            assert hasattr(answer, 'retrieval_method'), "答案必须有retrieval_method字段"
            
        except Exception as e:
            pytest.fail(f"Query Agent不应该因为输入格式而抛出异常: {e}")
    
    @pytest.mark.asyncio
    @given(query=st.text(min_size=1, max_size=200))
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    async def test_non_empty_input_always_processed(self, query):
        """
        属性17: 非空输入必须被处理
        
        对于任何非空字符串输入，Query Agent必须尝试处理
        （即使无法找到答案，也应该返回有意义的响应）
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock检索服务
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证：必须返回答案对象
        assert answer is not None, "非空输入必须返回答案对象"
        
        # 验证：答案必须有内容（即使是"无法回答"的提示）
        assert answer.content, "答案必须有内容"
        assert isinstance(answer.content, str), "答案内容必须是字符串"
    
    @pytest.mark.asyncio
    @given(
        query=st.from_regex(r'[!@#$%^&*()_+\-=\[\]{};:\'",.<>?/\\|`~]{1,50}', fullmatch=True)
    )
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    async def test_accepts_special_characters(self, query):
        """
        属性17: 接受包含特殊字符的输入
        
        对于包含特殊字符的输入，Query Agent必须能够处理
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock检索服务
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 执行查询 - 不应该抛出异常
        try:
            answer = await agent.answer_query(query)
            assert answer is not None, "特殊字符输入必须返回答案对象"
        except Exception as e:
            pytest.fail(f"Query Agent不应该因为特殊字符而抛出异常: {e}")
    
    @pytest.mark.asyncio
    @given(
        query=st.from_regex(r'[\u4e00-\u9fa5]{1,100}', fullmatch=True)
    )
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    async def test_accepts_chinese_input(self, query):
        """
        属性17: 接受中文输入
        
        对于中文输入，Query Agent必须能够处理
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock检索服务
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证：必须返回答案对象
        assert answer is not None, "中文输入必须返回答案对象"
        assert answer.content, "中文输入必须有答案内容"
    
    @pytest.mark.asyncio
    @given(
        query=st.from_regex(r'[a-zA-Z0-9\s]{1,100}', fullmatch=True)
    )
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    async def test_accepts_english_input(self, query):
        """
        属性17: 接受英文输入
        
        对于英文输入，Query Agent必须能够处理
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock检索服务
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证：必须返回答案对象
        assert answer is not None, "英文输入必须返回答案对象"
        assert answer.content, "英文输入必须有答案内容"
    
    @pytest.mark.asyncio
    @given(
        query=st.from_regex(r'[a-zA-Z0-9\u4e00-\u9fa5\s]{1,100}', fullmatch=True)
    )
    @settings(
        max_examples=10,
        deadline=None,
        suppress_health_check=[HealthCheck.function_scoped_fixture]
    )
    async def test_accepts_mixed_language_input(self, query):
        """
        属性17: 接受中英文混合输入
        
        对于中英文混合输入，Query Agent必须能够处理
        """
        # 创建mock检索服务
        mock_retrieval = MagicMock(spec=RetrievalService)
        
        # 创建Query Agent
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock检索服务
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证：必须返回答案对象
        assert answer is not None, "中英文混合输入必须返回答案对象"
        assert answer.content, "中英文混合输入必须有答案内容"


# ============================================================================
# 边缘情况测试
# ============================================================================

class TestInputAcceptanceEdgeCases:
    """输入接受性边缘情况测试"""
    
    @pytest.mark.asyncio
    async def test_empty_string_input(self):
        """空字符串输入必须被接受"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # 空字符串
        answer = await agent.answer_query("")
        
        assert answer is not None, "空字符串必须返回答案对象"
        assert answer.content, "空字符串必须有答案内容（提示）"
    
    @pytest.mark.asyncio
    async def test_whitespace_only_input(self):
        """只有空格的输入必须被接受"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # 只有空格
        answer = await agent.answer_query("   ")
        
        assert answer is not None, "只有空格的输入必须返回答案对象"
        assert answer.content, "只有空格的输入必须有答案内容"
    
    @pytest.mark.asyncio
    async def test_very_long_input(self):
        """非常长的输入必须被接受"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock检索服务
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 非常长的输入（1000字符）
        long_query = "如何申请奖学金" * 100
        
        try:
            answer = await agent.answer_query(long_query)
            assert answer is not None, "长输入必须返回答案对象"
        except Exception as e:
            pytest.fail(f"Query Agent不应该因为输入过长而抛出异常: {e}")
    
    @pytest.mark.asyncio
    async def test_unicode_emoji_input(self):
        """包含emoji的输入必须被接受"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock检索服务
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 包含emoji
        emoji_query = "如何申请奖学金？😊👍"
        
        try:
            answer = await agent.answer_query(emoji_query)
            assert answer is not None, "包含emoji的输入必须返回答案对象"
        except Exception as e:
            pytest.fail(f"Query Agent不应该因为emoji而抛出异常: {e}")
    
    @pytest.mark.asyncio
    async def test_newline_input(self):
        """包含换行符的输入必须被接受"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock检索服务
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 包含换行符
        multiline_query = "如何申请奖学金？\n需要什么材料？\n截止日期是什么时候？"
        
        try:
            answer = await agent.answer_query(multiline_query)
            assert answer is not None, "包含换行符的输入必须返回答案对象"
        except Exception as e:
            pytest.fail(f"Query Agent不应该因为换行符而抛出异常: {e}")
    
    @pytest.mark.asyncio
    async def test_sql_injection_like_input(self):
        """类似SQL注入的输入必须被安全处理"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock检索服务
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 类似SQL注入的输入
        malicious_query = "'; DROP TABLE users; --"
        
        try:
            answer = await agent.answer_query(malicious_query)
            assert answer is not None, "恶意输入必须被安全处理"
        except Exception as e:
            pytest.fail(f"Query Agent不应该因为恶意输入而抛出异常: {e}")
    
    @pytest.mark.asyncio
    async def test_html_tags_input(self):
        """包含HTML标签的输入必须被接受"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock检索服务
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 包含HTML标签
        html_query = "<script>alert('test')</script>如何申请奖学金"
        
        try:
            answer = await agent.answer_query(html_query)
            assert answer is not None, "包含HTML标签的输入必须被安全处理"
        except Exception as e:
            pytest.fail(f"Query Agent不应该因为HTML标签而抛出异常: {e}")


# ============================================================================
# 常见自然语言查询测试
# ============================================================================

class TestCommonNaturalLanguageQueries:
    """常见自然语言查询测试"""
    
    @pytest.mark.asyncio
    @pytest.mark.parametrize("query", [
        "如何申请奖学金？",
        "选课系统在哪里",
        "图书馆开放时间",
        "怎么办理休学",
        "毕业论文格式要求",
        "校园网怎么连接",
        "食堂营业时间",
        "如何查询成绩",
        "转专业需要什么条件",
        "宿舍申请流程"
    ])
    async def test_common_questions_accepted(self, query):
        """常见问题必须被接受"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock检索服务
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证：必须返回答案对象
        assert answer is not None, f"常见问题必须返回答案对象: {query}"
        assert answer.content, f"常见问题必须有答案内容: {query}"
    
    @pytest.mark.asyncio
    @pytest.mark.parametrize("query", [
        "？？？",
        "!!!",
        "...",
        "---",
        "###",
    ])
    async def test_punctuation_only_accepted(self, query):
        """只有标点符号的输入必须被接受"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock检索服务
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证：必须返回答案对象
        assert answer is not None, f"标点符号输入必须返回答案对象: {query}"
    
    @pytest.mark.asyncio
    @pytest.mark.parametrize("query", [
        "how to apply for scholarship",
        "where is the library",
        "what time does the cafeteria open",
    ])
    async def test_english_questions_accepted(self, query):
        """英文问题必须被接受"""
        mock_retrieval = MagicMock(spec=RetrievalService)
        agent = QueryAgent(
            retrieval_service=mock_retrieval,
            relevance_threshold=0.5,
            llm_client=None
        )
        
        # Mock检索服务
        agent._search_knowledge_base = AsyncMock(return_value=[])
        agent._search_web = AsyncMock(return_value=[])
        agent._automate_web_operation = AsyncMock(return_value=None)
        
        # 执行查询
        answer = await agent.answer_query(query)
        
        # 验证：必须返回答案对象
        assert answer is not None, f"英文问题必须返回答案对象: {query}"
        assert answer.content, f"英文问题必须有答案内容: {query}"
