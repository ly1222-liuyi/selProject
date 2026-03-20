"""
查询分析属性测试
Feature: campus-knowledge-agent, Property 6: 查询关键词提取
验证需求: 2.1

使用Hypothesis进行基于属性的测试
"""

import pytest
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from typing import List

from app.services.retrieval import RetrievalService
from app.services.knowledge_base import KnowledgeBaseService


# ============================================================================
# 测试fixtures
# ============================================================================

@pytest.fixture
def retrieval_service(test_db_session):
    """创建检索服务实例"""
    kb_service = KnowledgeBaseService(test_db_session)
    return RetrievalService(kb_service)


# ============================================================================
# 数据生成策略
# ============================================================================

@st.composite
def chinese_query_strategy(draw):
    """生成中文查询"""
    # 常见查询模板
    templates = [
        "如何{}",
        "{}在哪里",
        "{}怎么办",
        "请问{}",
        "{}的流程是什么",
        "{}需要什么材料",
    ]
    
    # 查询主题
    topics = [
        "选课", "报名", "考试", "成绩查询", "奖学金申请",
        "图书馆借书", "宿舍申请", "毕业论文", "实习",
        "转专业", "休学", "复学", "退学"
    ]
    
    template = draw(st.sampled_from(templates))
    topic = draw(st.sampled_from(topics))
    
    return template.format(topic)


@st.composite
def query_with_keywords_strategy(draw):
    """生成包含明确关键词的查询"""
    keywords = draw(st.lists(
        st.sampled_from([
            "选课", "考试", "成绩", "奖学金", "图书馆",
            "宿舍", "食堂", "教室", "实验室", "招生"
        ]),
        min_size=1,
        max_size=3,
        unique=True
    ))
    
    # 构建查询
    query = "请问" + "和".join(keywords) + "的相关信息"
    return query, keywords


# ============================================================================
# 属性测试
# ============================================================================

class TestQueryAnalysisProperty:
    """
    测试查询关键词提取
    Feature: campus-knowledge-agent, Property 6: 查询关键词提取
    """
    
    @given(st.text(min_size=1, max_size=200))
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_analyze_query_returns_structure(self, retrieval_service, query):
        """
        属性 6: 查询关键词提取 - 结构完整性
        对于任何查询，analyze_query应该返回包含所有必需字段的结构
        
        验证需求: 2.1
        """
        result = retrieval_service.analyze_query(query)
        
        # 验证返回结构
        assert isinstance(result, dict)
        assert 'original_query' in result
        assert 'keywords' in result
        assert 'entities' in result
        assert 'intent' in result
        assert 'department' in result
        
        # 验证字段类型
        assert isinstance(result['original_query'], str)
        assert isinstance(result['keywords'], list)
        assert isinstance(result['entities'], list)
        assert isinstance(result['intent'], str)
        assert result['department'] is None or isinstance(result['department'], str)
    
    @given(chinese_query_strategy())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_extract_keywords_from_chinese_query(self, retrieval_service, query):
        """
        属性 6: 查询关键词提取 - 中文查询
        对于任何中文查询，应该能提取出关键词
        
        验证需求: 2.1
        """
        keywords = retrieval_service.extract_keywords(query)
        
        # 验证返回类型
        assert isinstance(keywords, list)
        
        # 验证关键词都是字符串
        for keyword in keywords:
            assert isinstance(keyword, str)
            assert len(keyword) > 0
    
    @given(query_with_keywords_strategy())
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_keywords_present_in_query(self, retrieval_service, query_and_keywords):
        """
        属性 6: 查询关键词提取 - 关键词存在性
        提取的关键词应该在原始查询中出现
        
        验证需求: 2.1
        """
        query, expected_keywords = query_and_keywords
        extracted_keywords = retrieval_service.extract_keywords(query)
        
        # 至少应该提取出一些预期的关键词
        if expected_keywords:
            found_keywords = [
                kw for kw in expected_keywords
                if kw in extracted_keywords
            ]
            # 至少找到一个预期关键词
            assert len(found_keywords) > 0, \
                f"应该从查询'{query}'中提取出关键词{expected_keywords}，但只提取到{extracted_keywords}"


class TestKeywordExtractionEdgeCases:
    """测试关键词提取的边缘情况"""
    
    def test_empty_query(self, retrieval_service):
        """空查询应该返回空关键词列表"""
        keywords = retrieval_service.extract_keywords("")
        assert keywords == []
    
    def test_whitespace_only_query(self, retrieval_service):
        """纯空格查询应该返回空关键词列表"""
        keywords = retrieval_service.extract_keywords("   ")
        assert keywords == []
    
    def test_single_word_query(self, retrieval_service):
        """单词查询应该返回该词（如果不是停用词）"""
        keywords = retrieval_service.extract_keywords("选课")
        assert "选课" in keywords
    
    def test_stopwords_filtered(self, retrieval_service):
        """停用词应该被过滤"""
        keywords = retrieval_service.extract_keywords("的了在是我有")
        # 停用词应该被过滤掉
        assert len(keywords) == 0
    
    def test_mixed_stopwords_and_keywords(self, retrieval_service):
        """混合停用词和关键词的查询"""
        keywords = retrieval_service.extract_keywords("我想要选课")
        # 应该提取出"选课"，过滤掉"我"、"想"、"要"
        assert "选课" in keywords
        assert "我" not in keywords
    
    def test_duplicate_keywords_removed(self, retrieval_service):
        """重复的关键词应该被去重"""
        keywords = retrieval_service.extract_keywords("选课选课选课")
        # 应该只返回一个"选课"
        assert keywords.count("选课") == 1
    
    def test_long_query_with_tfidf(self, retrieval_service):
        """长查询应该使用TF-IDF提取关键词"""
        long_query = "我想了解一下关于计算机学院软件工程专业的选课流程和课程安排，以及如何申请奖学金"
        keywords = retrieval_service.extract_keywords(long_query)
        
        # 应该提取出重要关键词
        assert len(keywords) > 0
        # 重要词汇应该被提取
        important_words = ["计算机", "软件工程", "选课", "课程", "奖学金"]
        found = [w for w in important_words if any(w in kw for kw in keywords)]
        assert len(found) > 0


class TestQueryAnalysisEdgeCases:
    """测试查询分析的边缘情况"""
    
    def test_empty_query_analysis(self, retrieval_service):
        """空查询的分析结果"""
        result = retrieval_service.analyze_query("")
        
        assert result['original_query'] == ""
        assert result['keywords'] == []
        assert result['entities'] == []
        assert result['intent'] == 'unknown'
        assert result['department'] is None
    
    def test_query_with_college_entity(self, retrieval_service):
        """包含学院实体的查询"""
        result = retrieval_service.analyze_query("计算机学院的招生信息")
        
        # 应该识别出学院实体
        college_entities = [e for e in result['entities'] if e['type'] == 'college']
        assert len(college_entities) > 0
        assert any('计算机' in e['value'] for e in college_entities)
    
    def test_query_with_intent(self, retrieval_service):
        """包含明确意图的查询"""
        result = retrieval_service.analyze_query("如何申请奖学金")
        
        # 应该识别出奖学金相关意图
        assert result['intent'] == 'scholarship'
    
    def test_query_with_department(self, retrieval_service):
        """包含部门信息的查询"""
        result = retrieval_service.analyze_query("教务处的选课时间")
        
        # 应该识别出部门
        assert result['department'] == '教务处'


class TestKeywordExtractionConsistency:
    """测试关键词提取的一致性"""
    
    @given(st.text(min_size=1, max_size=100))
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_keyword_extraction_idempotent(self, retrieval_service, query):
        """
        属性 6: 查询关键词提取 - 幂等性
        对于任何查询，多次提取关键词应该返回相同结果
        
        验证需求: 2.1
        """
        keywords1 = retrieval_service.extract_keywords(query)
        keywords2 = retrieval_service.extract_keywords(query)
        
        assert keywords1 == keywords2
    
    @given(st.text(min_size=1, max_size=100))
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
    def test_analyze_query_idempotent(self, retrieval_service, query):
        """
        属性 6: 查询关键词提取 - 分析幂等性
        对于任何查询，多次分析应该返回相同结果
        
        验证需求: 2.1
        """
        result1 = retrieval_service.analyze_query(query)
        result2 = retrieval_service.analyze_query(query)
        
        assert result1 == result2


class TestKeywordQuality:
    """测试关键词质量"""
    
    def test_keywords_not_too_short(self, retrieval_service):
        """关键词不应该太短（过滤单字符）"""
        keywords = retrieval_service.extract_keywords("我要去图书馆借书看")
        
        # 所有关键词长度应该大于1
        for keyword in keywords:
            assert len(keyword) > 1, f"关键词'{keyword}'太短"
    
    def test_keywords_limit(self, retrieval_service):
        """关键词数量应该有限制"""
        long_query = "选课 考试 成绩 奖学金 图书馆 宿舍 食堂 教室 实验室 招生 录取 毕业 论文 答辩 活动"
        keywords = retrieval_service.extract_keywords(long_query, top_k=5)
        
        # 应该限制在top_k个
        assert len(keywords) <= 5
    
    def test_keywords_order_preserved(self, retrieval_service):
        """关键词应该保持出现顺序（去重后）"""
        query = "选课和考试和成绩"
        keywords = retrieval_service.extract_keywords(query)
        
        # 验证关键词顺序
        if "选课" in keywords and "考试" in keywords:
            assert keywords.index("选课") < keywords.index("考试")
