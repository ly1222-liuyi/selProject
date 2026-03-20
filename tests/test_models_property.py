"""
数据模型属性测试
Feature: campus-knowledge-agent, Property 2: 文档字段完整性
验证需求: 1.3

使用Hypothesis进行基于属性的测试
"""

import pytest
from hypothesis import given, strategies as st, settings
from datetime import datetime, timedelta
import hashlib

from app.models.policy_document import PolicyDocument
from app.models.crawler_task import CrawlerTask, CrawlRule


# ============================================================================
# 数据生成策略
# ============================================================================

@st.composite
def policy_document_strategy(draw):
    """
    生成随机的PolicyDocument数据
    确保包含所有必需字段
    """
    title = draw(st.text(min_size=1, max_size=500))
    content = draw(st.text(min_size=1, max_size=10000))
    summary = draw(st.one_of(st.none(), st.text(max_size=1000)))
    # 生成更简单的URL格式
    source_url = draw(st.text(min_size=10, max_size=1000))
    source_department = draw(st.one_of(st.none(), st.text(max_size=200)))
    
    # 生成合理的日期范围
    base_date = datetime(2020, 1, 1)
    days_offset = draw(st.integers(min_value=0, max_value=2000))
    publish_date = base_date + timedelta(days=days_offset)
    
    tags = draw(st.one_of(st.none(), st.lists(st.text(min_size=1, max_size=50), max_size=10)))
    
    return {
        'title': title,
        'content': content,
        'summary': summary,
        'source_url': source_url,
        'source_department': source_department,
        'publish_date': publish_date,
        'tags': tags,
        'extra_metadata': {}
    }


@st.composite
def crawl_rule_strategy(draw):
    """生成随机的CrawlRule数据"""
    selector = draw(st.text(min_size=1, max_size=200))
    extract_fields = draw(st.lists(st.text(min_size=1, max_size=50), min_size=1, max_size=10))
    follow_links = draw(st.booleans())
    max_depth = draw(st.integers(min_value=1, max_value=10))
    
    return CrawlRule(
        selector=selector,
        extract_fields=extract_fields,
        follow_links=follow_links,
        max_depth=max_depth
    )


# ============================================================================
# 属性测试
# ============================================================================

class TestPolicyDocumentProperties:
    """
    测试PolicyDocument的属性
    Feature: campus-knowledge-agent, Property 2: 文档字段完整性
    """
    
    @given(policy_document_strategy())
    @settings(max_examples=100)
    def test_document_has_required_fields(self, doc_data):
        """
        属性 2: 文档字段完整性
        对于任何从HTML提取的政策文档，提取结果必须包含所有必需字段
        
        验证需求: 1.3
        """
        # 创建文档对象
        doc = PolicyDocument(**doc_data)
        
        # 验证所有必需字段都存在且非空
        assert doc.title is not None and len(doc.title) > 0, "标题不能为空"
        assert doc.content is not None and len(doc.content) > 0, "内容不能为空"
        assert doc.source_url is not None and len(doc.source_url) > 0, "来源URL不能为空"
        
        # 验证时间字段有默认值
        assert doc.crawl_date is not None, "爬取时间应该有默认值"
        assert doc.last_update_date is not None, "最后更新时间应该有默认值"
        
        # 验证状态有默认值
        assert doc.status is not None, "状态应该有默认值"
    
    @given(st.text(min_size=1, max_size=10000))
    @settings(max_examples=100)
    def test_content_hash_generation(self, content):
        """
        测试内容指纹生成
        对于任何内容，应该能生成一致的SHA256哈希
        """
        # 生成哈希
        hash1 = PolicyDocument.generate_content_hash(content)
        hash2 = PolicyDocument.generate_content_hash(content)
        
        # 验证哈希一致性
        assert hash1 == hash2, "相同内容应该生成相同的哈希"
        assert len(hash1) == 64, "SHA256哈希应该是64个字符"
        
        # 验证哈希是十六进制
        assert all(c in '0123456789abcdef' for c in hash1), "哈希应该是十六进制字符串"
    
    @given(policy_document_strategy(), policy_document_strategy())
    @settings(max_examples=50)
    def test_different_content_different_hash(self, doc_data1, doc_data2):
        """
        测试不同内容生成不同哈希
        """
        # 确保内容不同
        if doc_data1['content'] == doc_data2['content']:
            doc_data2['content'] = doc_data2['content'] + "_different"
        
        hash1 = PolicyDocument.generate_content_hash(doc_data1['content'])
        hash2 = PolicyDocument.generate_content_hash(doc_data2['content'])
        
        assert hash1 != hash2, "不同内容应该生成不同的哈希"


class TestCrawlRuleProperties:
    """测试CrawlRule的属性"""
    
    @given(crawl_rule_strategy())
    @settings(max_examples=100)
    def test_crawl_rule_serialization(self, rule):
        """
        测试CrawlRule序列化和反序列化
        对于任何CrawlRule，序列化后再反序列化应该得到等价的对象
        """
        # 序列化
        rule_dict = rule.to_dict()
        
        # 验证字典包含所有字段
        assert 'selector' in rule_dict
        assert 'extract_fields' in rule_dict
        assert 'follow_links' in rule_dict
        assert 'max_depth' in rule_dict
        
        # 反序列化
        rule_restored = CrawlRule.from_dict(rule_dict)
        
        # 验证往返一致性
        assert rule_restored.selector == rule.selector
        assert rule_restored.extract_fields == rule.extract_fields
        assert rule_restored.follow_links == rule.follow_links
        assert rule_restored.max_depth == rule.max_depth
    
    @given(crawl_rule_strategy())
    @settings(max_examples=100)
    def test_crawl_rule_has_required_fields(self, rule):
        """
        测试CrawlRule包含所有必需字段
        """
        assert rule.selector is not None and len(rule.selector) > 0
        assert rule.extract_fields is not None and len(rule.extract_fields) > 0
        assert rule.follow_links is not None
        assert rule.max_depth is not None and rule.max_depth >= 1


class TestCrawlerTaskProperties:
    """测试CrawlerTask的属性"""
    
    @given(
        st.text(min_size=1, max_size=200),
        st.text(min_size=10, max_size=1000),
        st.lists(crawl_rule_strategy(), min_size=1, max_size=5)
    )
    @settings(max_examples=50)
    def test_crawler_task_creation(self, name, target_url, rules):
        """
        测试CrawlerTask创建
        验证任务包含所有必需字段
        """
        # 将CrawlRule转换为字典列表
        rules_dict = [rule.to_dict() for rule in rules]
        
        task = CrawlerTask(
            name=name,
            target_url=target_url,
            crawl_rules=rules_dict
        )
        
        # 验证必需字段
        assert task.name is not None and len(task.name) > 0
        assert task.target_url is not None and len(task.target_url) > 0
        assert task.crawl_rules is not None and len(task.crawl_rules) > 0
        assert task.status is not None  # 应该有默认值
        assert task.created_at is not None
        assert task.updated_at is not None


# ============================================================================
# 边缘情况测试
# ============================================================================

class TestEdgeCases:
    """测试边缘情况"""
    
    def test_empty_content_hash(self):
        """测试空内容的哈希生成"""
        hash_val = PolicyDocument.generate_content_hash("")
        assert len(hash_val) == 64
        assert hash_val == hashlib.sha256(b"").hexdigest()
    
    def test_very_long_content_hash(self):
        """测试超长内容的哈希生成"""
        long_content = "a" * 1000000  # 1MB内容
        hash_val = PolicyDocument.generate_content_hash(long_content)
        assert len(hash_val) == 64
    
    def test_unicode_content_hash(self):
        """测试Unicode内容的哈希生成"""
        unicode_content = "你好世界🌍测试内容"
        hash_val = PolicyDocument.generate_content_hash(unicode_content)
        assert len(hash_val) == 64
